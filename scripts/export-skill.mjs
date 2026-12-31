#!/usr/bin/env node
/**
 * Export the portable skill folder to ../douyin-game-studio-skill
 * (or --out <dir>) and optionally verify it with --check.
 *
 * The canonical source is always skills/douyin-game-studio/ inside this
 * plugin package. Never edit the exported copy by hand; run this script.
 */
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..');
const SRC = path.join(ROOT, 'skills', 'douyin-game-studio');
const DEFAULT_OUT = path.resolve(ROOT, '..', 'douyin-game-studio-skill');

function parseArgs(argv) {
  let check = false;
  let out = DEFAULT_OUT;
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--check') check = true;
    else if (arg === '--out') {
      if (!argv[i + 1]) throw new Error('--out requires a directory');
      out = path.resolve(argv[++i]);
    } else if (arg === '--help' || arg === '-h') {
      console.log('Usage: node scripts/export-skill.mjs [--out <dir>] [--check]');
      process.exit(0);
    } else {
      throw new Error(`Unknown argument: ${arg}`);
    }
  }
  return { check, out };
}

function walk(dir, base = dir) {
  if (!fs.existsSync(dir)) return [];
  const entries = [];
  for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
    if (ent.name === '.DS_Store' || ent.name === 'Thumbs.db' || ent.name === '__pycache__') continue;
    const full = path.join(dir, ent.name);
    if (ent.isDirectory()) entries.push(...walk(full, base));
    else if (ent.isFile()) entries.push({ rel: path.relative(base, full).split(path.sep).join('/'), full });
  }
  return entries.sort((a, b) => a.rel.localeCompare(b.rel));
}

function sha256(file) {
  return crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
}

function snapshot(dir) {
  const files = walk(dir).map(({ rel, full }) => ({ rel, bytes: fs.statSync(full).size, sha256: sha256(full) }));
  const aggregate = crypto.createHash('sha256');
  for (const f of files) aggregate.update(`${f.rel}\0${f.sha256}\0${f.bytes}\n`);
  return { dir, fileCount: files.length, bytes: files.reduce((n, f) => n + f.bytes, 0), aggregateSha256: aggregate.digest('hex'), files };
}

function compareSnapshots(a, b) {
  const mapA = new Map(a.files.map((f) => [f.rel, f]));
  const mapB = new Map(b.files.map((f) => [f.rel, f]));
  const missing = [];
  const extra = [];
  const changed = [];
  for (const [rel, fa] of mapA) {
    const fb = mapB.get(rel);
    if (!fb) missing.push(rel);
    else if (fa.sha256 !== fb.sha256 || fa.bytes !== fb.bytes) changed.push(rel);
  }
  for (const rel of mapB.keys()) if (!mapA.has(rel)) extra.push(rel);
  return { equal: missing.length === 0 && extra.length === 0 && changed.length === 0, missing, extra, changed };
}

function copySkill(src, dest) {
  const resolvedDest = path.resolve(dest);
  const forbidden = new Set([path.parse(resolvedDest).root, ROOT, SRC, ROOT.toLowerCase()]);
  if (forbidden.has(resolvedDest) || forbidden.has(resolvedDest.toLowerCase()) || resolvedDest.startsWith(SRC + path.sep)) {
    throw new Error(`Refusing unsafe export destination: ${resolvedDest}`);
  }
  if (!fs.existsSync(SRC)) throw new Error(`Missing skill source: ${SRC}`);
  if (fs.existsSync(resolvedDest)) fs.rmSync(resolvedDest, { recursive: true, force: true });
  fs.mkdirSync(path.dirname(resolvedDest), { recursive: true });
  fs.cpSync(SRC, resolvedDest, {
    recursive: true,
    errorOnExist: true,
    filter: (source) => !/[\\/](__pycache__|\.DS_Store|Thumbs\.db)([\\/]|$)/.test(source),
  });
  return resolvedDest;
}

try {
  const { check, out } = parseArgs(process.argv.slice(2));
  if (!fs.existsSync(SRC)) throw new Error(`Missing skill source: ${SRC}`);
  if (check) {
    if (!fs.existsSync(out)) {
      console.error(JSON.stringify({ ok: false, error: 'export directory missing', out }, null, 2));
      process.exit(1);
    }
    const cmp = compareSnapshots(snapshot(SRC), snapshot(out));
    console.log(JSON.stringify({ ok: cmp.equal, mode: 'check', source: SRC, out, ...cmp }, null, 2));
    process.exit(cmp.equal ? 0 : 1);
  }
  const dest = copySkill(SRC, out);
  const cmp = compareSnapshots(snapshot(SRC), snapshot(dest));
  if (!cmp.equal) {
    console.error(JSON.stringify({ ok: false, error: 'export verification failed', ...cmp }, null, 2));
    process.exit(1);
  }
  const info = snapshot(dest);
  console.log(JSON.stringify({ ok: true, mode: 'export', source: SRC, out: dest, fileCount: info.fileCount, bytes: info.bytes, aggregateSha256: info.aggregateSha256 }, null, 2));
} catch (error) {
  console.error(String(error && error.message ? error.message : error));
  process.exit(2);
}
