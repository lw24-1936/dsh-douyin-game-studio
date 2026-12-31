#!/usr/bin/env python3
"""Validate asset-license-manifest.json and licensing/file hashes.

This is a static compliance helper, not legal advice. It enforces the default
open-source/commercial allowlist used by douyin-game-studio, verifies that
license files exist, checks sha256 values, and ensures a BGM entry is present
when --require-bgm is requested.

Exit codes: 0 = pass, 1 = validation errors, 2 = usage / unreadable manifest.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path, PurePosixPath
from typing import Any

FONT_LICENSES = {"OFL-1.1", "Apache-2.0", "MIT", "CC0-1.0", "BSD-3-Clause"}
ASSET_LICENSES = FONT_LICENSES | {"CC-BY-3.0", "CC-BY-4.0", "CC-BY-SA-3.0", "CC-BY-SA-4.0"}
SHARE_ALIKE = {"CC-BY-SA-3.0", "CC-BY-SA-4.0"}
ASSET_TYPES = {"font", "audio", "image", "icon", "model", "other"}
AUDIO_SUBTYPES = {"bgm", "sfx", "voice", "ambient", "other"}
HEX = set("0123456789abcdef")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_child(base: Path, raw: str) -> Path | None:
    """Resolve a relative manifest path under base; return None for escapes/absolutes."""
    if not isinstance(raw, str) or not raw.strip():
        return None
    if Path(raw).is_absolute() or PurePosixPath(raw.replace("\\", "/")).is_absolute():
        return None
    p = (base / raw).resolve()
    try:
        p.relative_to(base.resolve())
    except ValueError:
        return None
    return p


def validate(manifest_path: Path, project_dir: Path | None, require_bgm: bool, douyin_profile: bool) -> dict[str, Any]:
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    def err(code: str, message: str, asset_id: str | None = None) -> None:
        errors.append({"code": code, "asset_id": asset_id, "message": message})

    def warn(code: str, message: str, asset_id: str | None = None) -> None:
        warnings.append({"code": code, "asset_id": asset_id, "message": message})

    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - usage error must be reported clearly
        err("MANIFEST_UNREADABLE", f"cannot read JSON: {exc}")
        return {"ok": False, "scope": "static manifest/file audit; not legal advice", "errors": errors, "warnings": warnings}

    if not isinstance(data, dict):
        err("MANIFEST_INVALID", "manifest root must be a JSON object")
        return {"ok": False, "scope": "static manifest/file audit; not legal advice", "errors": errors, "warnings": warnings}

    assets = data.get("assets")
    if not isinstance(assets, list):
        err("MANIFEST_INVALID", "manifest must contain an 'assets' array")
        assets = []
    if not data.get("project"):
        warn("PROJECT_MISSING", "top-level project id is missing")
    if not data.get("version"):
        warn("VERSION_MISSING", "top-level project version is missing")

    base = (project_dir if project_dir is not None else manifest_path.parent).resolve()
    if not base.is_dir():
        err("PROJECT_DIR_MISSING", f"base directory does not exist: {base}")
        return {"ok": False, "scope": "static manifest/file audit; not legal advice", "errors": errors, "warnings": warnings}

    seen_ids: set[str] = set()
    counts: dict[str, int] = {}
    valid_bgm = 0

    def need_str(asset: dict[str, Any], key: str, aid: str, code: str = "FIELD_MISSING") -> str | None:
        val = asset.get(key)
        if not isinstance(val, str) or not val.strip():
            err(code, f"missing or empty field: {key}", aid)
            return None
        return val.strip()

    for index, asset in enumerate(assets):
        aid = str(asset.get("id") or f"asset[{index}]") if isinstance(asset, dict) else f"asset[{index}]"
        if not isinstance(asset, dict):
            err("ASSET_INVALID", "asset entry must be an object", aid)
            continue
        type_ok = True
        asset_type = asset.get("type")
        if asset_type not in ASSET_TYPES:
            err("ASSET_TYPE_INVALID", f"type must be one of {sorted(ASSET_TYPES)}, got {asset_type!r}", aid)
            type_ok = False
        else:
            counts[asset_type] = counts.get(asset_type, 0) + 1

        if not isinstance(asset.get("id"), str) or not asset["id"].strip():
            err("ASSET_ID_MISSING", "asset id is required", aid)
        elif aid in seen_ids:
            err("ASSET_ID_DUPLICATE", f"duplicate asset id: {aid}", aid)
        else:
            seen_ids.add(aid)

        path_raw = need_str(asset, "path", aid)
        license_file_raw = need_str(asset, "license_file", aid)
        source = need_str(asset, "source", aid)
        author = need_str(asset, "author", aid)
        spdx = need_str(asset, "license_spdx", aid)
        generated = asset.get("generated")
        if not isinstance(generated, bool):
            err("GENERATED_INVALID", "generated must be true or false", aid)
            generated = False

        # License allowlist by type.
        if spdx:
            allowed = FONT_LICENSES if asset_type == "font" else ASSET_LICENSES
            if spdx not in allowed:
                code = "FONT_LICENSE_NOT_ALLOWED" if asset_type == "font" else "ASSET_LICENSE_NOT_ALLOWED"
                err(code, f"license_spdx {spdx!r} is not in the allowlist {sorted(allowed)}", aid)
            if spdx in SHARE_ALIKE:
                warn("SHARE_ALIKE_REVIEW", f"{spdx} requires derivative share-alike review before release", aid)

        if asset.get("commercial_use") is not True:
            err("COMMERCIAL_USE_NOT_ALLOWED", "commercial_use must be true for every shipped asset", aid)

        # File path checks.
        asset_path: Path | None = None
        if path_raw:
            asset_path = safe_child(base, path_raw)
            if asset_path is None:
                err("ASSET_PATH_UNSAFE", f"path must be a relative path inside base: {path_raw!r}", aid)
            elif not asset_path.is_file():
                err("ASSET_FILE_MISSING", f"file not found: {path_raw} (base: {base})", aid)
                asset_path = None

        # License evidence checks.
        if license_file_raw:
            license_path = safe_child(base, license_file_raw)
            if license_path is None:
                err("LICENSE_PATH_UNSAFE", f"license_file must be a relative path inside base: {license_file_raw!r}", aid)
            elif not license_path.is_file():
                err("LICENSE_FILE_MISSING", f"license file not found: {license_file_raw}", aid)
            elif license_path.stat().st_size == 0:
                err("LICENSE_FILE_EMPTY", f"license file is empty: {license_file_raw}", aid)
        if generated and not source:
            err("GENERATED_SOURCE_MISSING", "generated asset needs a generator/command in source", aid)

        # sha256 checks: required for fonts and BGM audio, optional-but-verified elsewhere.
        digest_raw = asset.get("sha256")
        if digest_raw is None:
            if asset_type == "font" or (asset_type == "audio" and asset.get("subtype") == "bgm"):
                err("SHA256_REQUIRED", "sha256 is required for fonts and BGM audio", aid)
            elif asset_path is not None:
                warn("SHA256_MISSING", "sha256 is not recorded for this asset", aid)
        else:
            digest = str(digest_raw).lower()
            if len(digest) != 64 or any(ch not in HEX for ch in digest):
                err("SHA256_INVALID", "sha256 must be a 64-character hex value", aid)
            elif asset_path is not None:
                actual = sha256_file(asset_path)
                if actual != digest:
                    err("SHA256_MISMATCH", f"sha256 mismatch: manifest={digest}, actual={actual}", aid)

        # Type-specific checks.
        if asset_type == "font":
            ext = asset_path.suffix.lower() if asset_path else Path(path_raw or "").suffix.lower()
            if douyin_profile and ext == ".woff2":
                err("FONT_WOFF2_DISALLOWED", "Douyin package fonts must not be .woff2; prefer .ttf (or .otf where supported)", aid)
            if ext not in {".ttf", ".otf", ".ttc"}:
                warn("FONT_FORMAT_REVIEW", f"font extension {ext or '(none)'} is not .ttf/.otf/.ttc", aid)

        if asset_type == "audio":
            subtype = asset.get("subtype")
            if subtype not in AUDIO_SUBTYPES:
                err("AUDIO_SUBTYPE_INVALID", f"audio subtype must be one of {sorted(AUDIO_SUBTYPES)}, got {subtype!r}", aid)
            if subtype == "bgm":
                loop = asset.get("loop")
                if loop is None:
                    warn("BGM_LOOP_METADATA_MISSING", "BGM has no loop metadata; fine for a one-shot/linear cue, otherwise add loop start/end samples", aid)
                elif isinstance(loop, dict):
                    start = loop.get("start_sample")
                    end = loop.get("end_sample")
                    if not isinstance(start, int) or not isinstance(end, int) or start < 0 or end <= start:
                        err("BGM_LOOP_INVALID", "loop.start_sample/end_sample must be non-negative integers with end > start", aid)
                    else:
                        sr = loop.get("sample_rate") or asset.get("sample_rate")
                        duration = asset.get("duration_seconds")
                        if isinstance(sr, (int, float)) and isinstance(duration, (int, float)):
                            if end > int(duration * sr) + 2:
                                err("BGM_LOOP_RANGE", f"loop.end_sample {end} exceeds duration*sample_rate ({duration * sr:.0f})", aid)
                else:
                    err("BGM_LOOP_INVALID", "loop must be an object or null", aid)
                # Count BGM only when the entry is structurally/legally valid enough.
                if subtype == "bgm":
                    valid_bgm += 1

        if asset_type in {"image", "icon", "model"}:
            ext = Path(path_raw or "").suffix.lower()
            if not ext:
                warn("ASSET_EXTENSION_MISSING", "asset path has no extension", aid)

    if require_bgm and valid_bgm == 0:
        err("BGM_REQUIRED", "manifest must include at least one audio asset with subtype 'bgm'")

    return {
        "ok": not errors,
        "scope": "static manifest/file/license allowlist audit; not gameplay QA or legal advice",
        "base": str(base),
        "manifest": str(manifest_path),
        "summary": {"assets": len(assets), "by_type": counts, "valid_bgm": valid_bgm, "errors": len(errors), "warnings": len(warnings)},
        "checks": {"require_bgm": require_bgm, "douyin_profile": douyin_profile},
        "errors": errors,
        "warnings": warnings,
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True, help="path to asset-license-manifest.json")
    p.add_argument("--project-dir", help="base directory for asset/license relative paths (default: manifest parent)")
    p.add_argument("--require-bgm", action="store_true", help="fail unless at least one audio asset with subtype bgm exists")
    p.add_argument("--douyin-profile", action="store_true", help="apply Douyin package font checks (e.g. reject .woff2)")
    p.add_argument("--json", action="store_true", dest="as_json", help="print machine-readable JSON")
    return p


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    args = build_parser().parse_args(argv)
    manifest = Path(args.manifest).expanduser().resolve()
    project = Path(args.project_dir).expanduser().resolve() if args.project_dir else None
    if not manifest.is_file():
        result = {"ok": False, "errors": [{"code": "MANIFEST_MISSING", "message": f"not found: {manifest}"}], "warnings": []}
        if args.as_json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"Asset audit: FAIL\n[FAIL] MANIFEST_MISSING: {manifest}")
        return 2
    result = validate(manifest, project, args.require_bgm, args.douyin_profile)
    if args.as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Asset audit: {'PASS' if result['ok'] else 'FAIL'} ({len(result['errors'])} errors, {len(result['warnings'])} warnings)")
        print("Scope:", result.get("scope", ""))
        for item in result["errors"]:
            print(f"[FAIL] {item['code']} {item.get('asset_id') or ''}: {item['message']}")
        for item in result["warnings"]:
            print(f"[WARN] {item['code']} {item.get('asset_id') or ''}: {item['message']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
