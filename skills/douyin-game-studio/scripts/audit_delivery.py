#!/usr/bin/env python3
"""Static delivery-package audit for a Douyin Xiaozhan game release.

Checks for expected documents, a readable game entry, cover dimensions/size,
optional ZIP integrity, and (when present) runs check_assets.py against the
asset-license manifest. It never launches a browser, so passing this script is
only a packaging smoke check, not proof of gameplay, audio quality, or legal
clearance.

Exit codes: 0 = pass, 1 = errors, 2 = usage / missing root.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

EXCLUDED_PARTS = {"node_modules", ".git", ".venv", "venv", "dist", "build", "__pycache__", "versions"}
MAX_COVER_BYTES = 10 * 1024 * 1024
DOC_PATTERNS: dict[str, list[str]] = {
    "readme": ["README.md", "README.*.md", "docs/README.md"],
    "design": ["DESIGN.md", "design.md", "GDD.md", "gdd.md", "docs/design*.md", "docs/DESIGN*.md", "docs/gdd*.md", "verification/level-design.md", "design-brief.md"],
    "test_report": ["test-report.md", "TEST_REPORT.md", "docs/test-report.md", "verification/acceptance-report.md", "verification/test-report.md", "*acceptance-report*.md"],
    "release_copy": ["release/listing-copy.md", "release-copy.md", "docs/release-copy.md", "listing-copy.md", "release-copy*.md"],
}
COVER_PATTERNS = [
    "release/listing/cover*.png", "release/listing/cover*.jpg", "release/listing/cover*.jpeg",
    "release/cover*.png", "release/cover*.jpg", "release/cover*.jpeg", "cover*.png", "cover*.jpg", "cover*.jpeg",
]


def has_excluded(path: Path, root: Path) -> bool:
    try:
        rel = path.relative_to(root)
    except ValueError:
        return True
    return any(part in EXCLUDED_PARTS for part in rel.parts) or len(rel.parts) > 4


def find_doc(root: Path, patterns: list[str]) -> str | None:
    candidates: list[Path] = []
    for pattern in patterns:
        for p in root.glob(pattern):
            if p.is_file() and not has_excluded(p, root):
                candidates.append(p)
    # Broader but bounded fallback for common alternative names.
    if not candidates:
        for p in root.rglob("*.md"):
            if p.is_file() and not has_excluded(p, root):
                name = p.name.lower()
                if any(key in name for key in ("design", "gdd", "test-report", "acceptance", "release-copy", "listing-copy")):
                    candidates.append(p)
    if not candidates:
        return None
    candidates = sorted(set(candidates), key=lambda p: (len(p.parts), str(p)))
    return candidates[0].relative_to(root).as_posix()


def png_size(path: Path) -> tuple[int, int] | None:
    with path.open("rb") as fh:
        head = fh.read(24)
    if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        w, h = struct.unpack(">II", head[16:24])
        return int(w), int(h)
    return None


def jpg_size(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None
    i = 2
    n = len(data)
    sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while i + 9 < n:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            continue
        if i + 2 > n:
            break
        seg_len = struct.unpack(">H", data[i:i + 2])[0]
        if seg_len < 2 or i + seg_len > n:
            break
        if marker in sof_markers and seg_len >= 7:
            h, w = struct.unpack(">HH", data[i + 3:i + 7])
            return int(w), int(h)
        i += seg_len
    return None


def image_size(path: Path) -> tuple[str | None, tuple[int, int] | None]:
    ext = path.suffix.lower()
    if ext == ".png":
        return "png", png_size(path)
    if ext in {".jpg", ".jpeg"}:
        return "jpeg", jpg_size(path)
    return ext.lstrip(".") or None, None


def discover_game(root: Path) -> Path | None:
    candidates: list[Path] = []
    for rel in ("index.html", "project/index.html"):
        p = root / rel
        if p.is_file():
            candidates.append(p)
    for p in sorted(root.glob("*.html")):
        if p.is_file() and p not in candidates and not any(key in p.name.lower() for key in ("cover", "preview", "debug")):
            candidates.append(p)
    return candidates[0] if candidates else None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def find_manifest(root: Path, explicit: str | None) -> Path | None:
    if explicit:
        p = Path(explicit)
        return p if p.is_absolute() else (root / p)
    for rel in ("licensing/asset-license-manifest.json", "asset-license-manifest.json", "verification/asset-license-manifest.json"):
        p = root / rel
        if p.is_file():
            return p
    return None


def run_asset_check(manifest: Path, root: Path, require_bgm: bool) -> dict[str, Any]:
    script = Path(__file__).resolve().with_name("check_assets.py")
    if not script.is_file():
        return {"ok": False, "errors": [{"code": "CHECK_ASSETS_MISSING", "message": f"helper not found: {script}"}], "warnings": []}
    cmd = [sys.executable, str(script), "--manifest", str(manifest), "--project-dir", str(root), "--douyin-profile", "--json"]
    if require_bgm:
        cmd.append("--require-bgm")
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"ok": False, "errors": [{"code": "CHECK_ASSETS_EXEC_FAILED", "message": str(exc)}], "warnings": []}
    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError:
        result = {"ok": False, "errors": [{"code": "CHECK_ASSETS_BAD_OUTPUT", "message": (proc.stderr or proc.stdout or "no output")[:500]}], "warnings": []}
    result["_exit_code"] = proc.returncode
    return result


def audit(
    root: Path,
    game_arg: str | None,
    zip_arg: str | None,
    cover_arg: str | None,
    manifest_arg: str | None,
    require_docs: bool,
    require_cover: bool,
    require_bgm: bool,
    require_assets: bool,
    strict_video: bool = False,  # retained for CLI compatibility; video probing is intentionally not bundled
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str, severity: str = "error", code: str | None = None) -> None:
        item = {"name": name, "passed": bool(passed), "severity": severity, "detail": detail}
        if code:
            item["code"] = code
        checks.append(item)
        if not passed and severity == "error":
            errors.append({"code": code or name.upper(), "message": detail})

    add("root_directory", root.is_dir(), str(root), "error", "ROOT_MISSING")
    if not root.is_dir():
        return {"ok": False, "scope": "static packaging/document audit only", "root": str(root), "checks": checks, "errors": errors, "summary": {"errors": len(errors)}}

    # Documents.
    docs: dict[str, str | None] = {}
    for name, patterns in DOC_PATTERNS.items():
        found = find_doc(root, patterns)
        docs[name] = found
        add(f"doc_{name}", bool(found), found or "missing", "error" if require_docs else "warning", f"DOC_{name.upper()}_MISSING")

    # Game entry (static hints only; gameplay must be proven by official selftest).
    game = Path(game_arg) if game_arg else discover_game(root)
    if game and not game.is_absolute():
        game = (root / game).resolve()
    game_info: dict[str, Any] = {}
    if game and game.is_file():
        html = game.read_text(encoding="utf-8", errors="replace")
        title = None
        import re
        m = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
        if m:
            title = " ".join(m.group(1).split())
        has_viewport = bool(re.search(r'<meta[^>]+name=["\']viewport["\']', html, re.I))
        has_script = bool(re.search(r"<script\b", html, re.I))
        has_canvas_or_canvas_ref = bool(re.search(r"<canvas\b|getContext\(|canvas", html, re.I))
        game_info = {
            "path": str(game), "bytes": game.stat().st_size, "title": title,
            "has_viewport": has_viewport, "has_script": has_script, "has_canvas_reference": has_canvas_or_canvas_ref,
        }
    add("game_entry_found", bool(game and game.is_file()), str(game) if game else "no index.html/project/index.html/top-level HTML found", "error", "GAME_ENTRY_MISSING")
    if game_info:
        add("html_title", bool(game_info.get("title")), game_info.get("title") or "missing <title>", "warning", "HTML_TITLE_MISSING")
        add("mobile_viewport", bool(game_info.get("has_viewport")), "viewport meta present" if game_info.get("has_viewport") else "missing viewport meta", "warning", "VIEWPORT_MISSING")
        add("game_script_present", bool(game_info.get("has_script")), "script tag present" if game_info.get("has_script") else "no script tag found", "warning", "GAME_SCRIPT_MISSING")

    # Cover.
    cover_path: Path | None = None
    if cover_arg:
        p = Path(cover_arg)
        cover_path = p if p.is_absolute() else (root / p)
    else:
        candidates: list[Path] = []
        for pattern in COVER_PATTERNS:
            candidates.extend([p for p in root.glob(pattern) if p.is_file() and not has_excluded(p, root)])
        if candidates:
            cover_path = sorted(set(candidates), key=lambda p: (len(p.parts), str(p)))[0]
    cover_info: dict[str, Any] = {}
    if cover_path is not None:
        exists = cover_path.is_file()
        add("cover_exists", exists, str(cover_path), "error" if require_cover else "warning", "COVER_MISSING")
        if exists:
            fmt, size = image_size(cover_path)
            bytes_ = cover_path.stat().st_size
            cover_info = {"path": str(cover_path), "format": fmt, "bytes": bytes_, "width": size[0] if size else None, "height": size[1] if size else None}
            add("cover_format", fmt in {"png", "jpeg"}, f"format={fmt}", "error", "COVER_FORMAT_INVALID")
            add("cover_readable_dimensions", size is not None and all(v > 0 for v in size), f"{size}" if size else "cannot read image dimensions", "error", "COVER_DIMENSIONS_UNREADABLE")
            add("cover_size_limit", bytes_ <= MAX_COVER_BYTES, f"{bytes_} bytes (limit {MAX_COVER_BYTES})", "error", "COVER_TOO_LARGE")
            if size:
                w, h = size
                add("cover_vertical", h > w, f"{w}x{h}", "error", "COVER_NOT_VERTICAL")
                ratio = w / h if h else 0
                add("cover_9x16_ratio", abs(ratio - 9 / 16) <= 0.02, f"ratio={ratio:.4f} (9:16={9/16:.4f})", "warning", "COVER_RATIO_DIFFERENT")
                add("cover_min_width", w >= 720, f"width={w}", "warning", "COVER_WIDTH_SMALL")
    else:
        add("cover_exists", False, "no cover image found (expected release/listing/cover-mobile-9x16.png)", "error" if require_cover else "warning", "COVER_MISSING")

    # Asset license manifest.
    manifest = find_manifest(root, manifest_arg)
    manifest_info: dict[str, Any] = {}
    if manifest is not None:
        exists = manifest.is_file()
        add("asset_manifest_exists", exists, str(manifest), "error", "ASSET_MANIFEST_MISSING")
        if exists:
            result = run_asset_check(manifest, root, require_bgm)
            manifest_info = {
                "path": str(manifest), "ok": bool(result.get("ok")), "summary": result.get("summary"),
                "errors": result.get("errors", []), "warnings": result.get("warnings", []), "exit_code": result.get("_exit_code"),
            }
            add("asset_license_audit", bool(result.get("ok")), json.dumps(result.get("summary") or {}, ensure_ascii=False), "error", "ASSET_LICENSE_AUDIT_FAILED")
            if result.get("errors"):
                add("asset_license_errors", False, "; ".join(f"{e.get('code')}: {e.get('message')}" for e in result.get("errors", [])[:5]), "error", "ASSET_LICENSE_AUDIT_FAILED")
    else:
        add("asset_manifest_exists", False, "no asset-license-manifest.json found", "error" if require_assets or require_bgm else "warning", "ASSET_MANIFEST_MISSING")

    # Optional ZIP.
    zip_info: dict[str, Any] = {}
    if zip_arg:
        zpath = Path(zip_arg)
        if not zpath.is_absolute():
            zpath = root / zpath
        exists = zpath.is_file()
        add("zip_exists", exists, str(zpath), "error", "ZIP_MISSING")
        if exists:
            zip_info["path"] = str(zpath)
            zip_info["bytes"] = zpath.stat().st_size
            zip_info["sha256"] = sha256_file(zpath)
            add("zip_nonempty", zip_info["bytes"] > 0, str(zip_info["bytes"]), "error", "ZIP_EMPTY")
            try:
                with zipfile.ZipFile(zpath) as zf:
                    names = zf.namelist()
                    bad = [n for n in names if PureWindowsUnsafe(n)]
                    corrupt = zf.testzip()
                    zip_info.update({"entries": len(names), "unsafe_entries": bad, "corrupt_member": corrupt})
                    add("zip_valid", corrupt is None, f"entries={len(names)}, corrupt={corrupt}", "error", "ZIP_CORRUPT")
                    add("zip_paths_safe", not bad, "all relative" if not bad else ", ".join(bad[:5]), "error", "ZIP_PATH_UNSAFE")
                    suspicious = [n for n in names if "cover-mobile" in n.lower() or n.startswith("verification/") or "/verification/" in n]
                    add("zip_no_delivery_artifacts", not suspicious, "none detected" if not suspicious else ", ".join(suspicious[:6]), "warning", "ZIP_CONTAINS_DELIVERY_ARTIFACTS")
            except (zipfile.BadZipFile, OSError) as exc:
                add("zip_valid", False, str(exc), "error", "ZIP_CORRUPT")

    video_info = {"requested": bool(strict_video), "note": "video probing is intentionally not bundled; use ffprobe externally if needed"}

    return {
        "ok": not errors,
        "scope": "static packaging/document smoke check only; not gameplay, visual, audio, or legal proof",
        "root": str(root),
        "game": game_info,
        "documents": docs,
        "cover": cover_info,
        "asset_manifest": manifest_info,
        "zip": zip_info,
        "video": video_info,
        "checks": checks,
        "errors": errors,
        "summary": {"checks": len(checks), "errors": len(errors), "warnings": sum(1 for c in checks if not c["passed"] and c["severity"] == "warning")},
    }


def PureWindowsUnsafe(name: str) -> bool:
    """Return True if a ZIP entry is absolute or escapes the extraction root."""
    n = name.replace("\\", "/")
    if not n or n.startswith("/"):
        return True
    if len(n) >= 2 and n[1] == ":":
        return True
    parts = [p for p in n.split("/") if p]
    return any(p == ".." for p in parts)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project_dir", help="delivery root containing README/docs/verification/release")
    p.add_argument("--game", help="HTML entry path (absolute or relative to project_dir); auto-discovers index/project/index.html")
    p.add_argument("--zip", help="optional release ZIP to validate and fingerprint")
    p.add_argument("--cover", help="optional cover image path; default discovers release/listing/cover*")
    p.add_argument("--manifest", help="optional asset-license-manifest.json path")
    p.add_argument("--require-docs", action="store_true", help="missing README/design/test report/release copy are errors")
    p.add_argument("--require-cover", action="store_true", help="missing or invalid cover is an error")
    p.add_argument("--require-bgm", action="store_true", help="require valid BGM entry in asset manifest")
    p.add_argument("--require-assets", action="store_true", help="require an asset-license manifest")
    p.add_argument("--strict-video", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--json", action="store_true", dest="as_json", help="print machine-readable JSON")
    return p


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    args = build_parser().parse_args(argv)
    root = Path(args.project_dir).expanduser().resolve()
    if not root.is_dir():
        print(f"error: project_dir does not exist: {root}", file=sys.stderr)
        return 2
    result = audit(
        root, args.game, args.zip, args.cover, args.manifest,
        args.require_docs, args.require_cover, args.require_bgm, args.require_assets, args.strict_video,
    )
    if args.as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Delivery audit: {'PASS' if result['ok'] else 'FAIL'} ({result['summary']['errors']} errors, {result['summary']['warnings']} warnings)")
        print("Scope:", result["scope"])
        for item in result["checks"]:
            mark = "PASS" if item["passed"] else ("FAIL" if item["severity"] == "error" else "WARN")
            print(f"[{mark}] {item['name']}: {item['detail']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
