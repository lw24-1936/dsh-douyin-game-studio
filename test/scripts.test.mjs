import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, '..');
const SCRIPTS = join(ROOT, 'skills', 'douyin-game-studio', 'scripts');
const GEN = join(SCRIPTS, 'generate_audio.py');
const CHECK = join(SCRIPTS, 'check_assets.py');
const AUDIT = join(SCRIPTS, 'audit_delivery.py');

const tmp = fs.mkdtempSync(join(os.tmpdir(), 'dsh-dgs-test-'));
after(() => fs.rmSync(tmp, { recursive: true, force: true }));

function runPython(args, options = {}) {
  const candidates = process.env.PYTHON
    ? [process.env.PYTHON]
    : (process.platform === 'win32' ? ['python', 'python3'] : ['python3', 'python']);
  let lastError = null;
  for (const bin of candidates) {
    const result = spawnSync(bin, args, {
      encoding: 'utf8',
      timeout: options.timeout ?? 120000,
      maxBuffer: 20 * 1024 * 1024,
      cwd: options.cwd ?? ROOT,
    });
    if (!result.error || result.error.code !== 'ENOENT') return result;
    lastError = result.error;
  }
  throw new Error(`Python 3 interpreter not available (${candidates.join(', ')}): ${lastError?.message}`);
}

function runJson(script, args, expectStatus = 0) {
  const result = runPython([script, ...args, '--json']);
  assert.equal(result.status, expectStatus, `unexpected exit=${result.status}\nstdout=${result.stdout}\nstderr=${result.stderr}`);
  return JSON.parse(result.stdout);
}

const sha256 = (file) => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const readJson = (file) => JSON.parse(fs.readFileSync(file, 'utf8'));
const writeJson = (file, obj) => {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, JSON.stringify(obj, null, 2) + '\n', 'utf8');
};

function parseWav(file) {
  const b = fs.readFileSync(file);
  assert.equal(b.toString('ascii', 0, 4), 'RIFF');
  assert.equal(b.toString('ascii', 8, 12), 'WAVE');
  let offset = 12;
  let fmt = null;
  let data = null;
  while (offset + 8 <= b.length) {
    const id = b.toString('ascii', offset, offset + 4);
    const size = b.readUInt32LE(offset + 4);
    const start = offset + 8;
    if (id === 'fmt ') {
      fmt = { format: b.readUInt16LE(start), channels: b.readUInt16LE(start + 2), sampleRate: b.readUInt32LE(start + 4), bits: b.readUInt16LE(start + 14) };
    } else if (id === 'data') {
      data = { offset: start, size };
    }
    offset = start + size + (size % 2);
  }
  assert.ok(fmt, 'missing fmt chunk');
  assert.ok(data, 'missing data chunk');
  const bytesPerFrame = fmt.channels * (fmt.bits / 8);
  return { ...fmt, ...data, frames: Math.floor(data.size / bytesPerFrame), byteLength: b.length };
}

let crcTable = null;
function crc32(buf) {
  if (!crcTable) {
    crcTable = new Uint32Array(256);
    for (let n = 0; n < 256; n++) {
      let c = n;
      for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
      crcTable[n] = c >>> 0;
    }
  }
  let c = 0xffffffff;
  for (const byte of buf) c = crcTable[(c ^ byte) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

function pngChunk(type, data) {
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length, 0);
  const t = Buffer.from(type, 'ascii');
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(Buffer.concat([t, data])), 0);
  return Buffer.concat([len, t, data, crc]);
}

function makePng(width, height) {
  const sig = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8; // bit depth
  ihdr[9] = 2; // RGB
  const stride = width * 3 + 1;
  const raw = Buffer.alloc(stride * height);
  for (let y = 0; y < height; y++) raw[y * stride] = 0;
  return Buffer.concat([sig, pngChunk('IHDR', ihdr), pngChunk('IDAT', zlib.deflateSync(raw)), pngChunk('IEND', Buffer.alloc(0))]);
}

test('generate_audio.py lists presets and produces a valid seamless-style loop WAV', () => {
  const list = JSON.parse(runPython([GEN, 'list']).stdout);
  for (const name of ['playground', 'puzzle', 'festival']) assert.ok(list.bgm[name], `missing bgm preset ${name}`);
  for (const name of ['click', 'bounce', 'success', 'fail', 'balance', 'alarm']) assert.ok(list.sfx[name], `missing sfx preset ${name}`);

  const wav = join(tmp, 'bgm', 'bgm_playground.wav');
  const result = runPython([GEN, 'bgm', '--preset', 'playground', '--bars', '1', '--seed', '3', '--out', wav], { timeout: 120000 });
  assert.equal(result.status, 0, result.stderr);
  const meta = JSON.parse(result.stdout);
  assert.equal(meta.type, 'bgm_loop');
  assert.equal(meta.license_spdx, 'CC0-1.0');
  assert.equal(meta.third_party_samples, false);
  assert.equal(meta.sample_rate, 44100);
  assert.equal(meta.channels, 2);
  assert.equal(meta.bits, 16);
  assert.ok(meta.duration_seconds > 1.5 && meta.duration_seconds < 4);
  assert.ok(meta.peak_dbfs <= -0.5 && meta.peak_dbfs >= -6, `peak ${meta.peak_dbfs}`);
  assert.ok(meta.rms_dbfs < -5, `rms ${meta.rms_dbfs}`);

  const info = parseWav(wav);
  assert.equal(info.format, 1);
  assert.equal(info.channels, 2);
  assert.equal(info.bits, 16);
  assert.equal(info.sampleRate, 44100);
  assert.equal(info.frames, meta.loop_end_sample);
  assert.equal(meta.loop_start_sample, 0);
  assert.ok(fs.existsSync(join(tmp, 'bgm', 'bgm_playground.loop.json')));
  const loop = readJson(join(tmp, 'bgm', 'bgm_playground.loop.json'));
  assert.equal(loop.loop_end_sample, info.frames);
  assert.equal(loop.bpm, 116);
  assert.equal(loop.bars, 1);
  assert.equal(loop.license_spdx, 'CC0-1.0');
  assert.equal(loop.third_party_samples, false);
  // Non-silent PCM with sane absolute values.
  const pcm = fs.readFileSync(wav);
  let maxAbs = 0;
  for (let i = info.offset; i + 1 < info.offset + info.size; i += 2) maxAbs = Math.max(maxAbs, Math.abs(pcm.readInt16LE(i)));
  assert.ok(maxAbs > 2000, `audio looks silent: maxAbs=${maxAbs}`);
  assert.ok(maxAbs < 32767);
});

test('generate_audio.py produces one-shot SFX with sidecar and reports missing ffmpeg honestly', () => {
  const wav = join(tmp, 'sfx', 'sfx_success.wav');
  const result = runPython([GEN, 'sfx', '--preset', 'success', '--out', wav, '--mp3']);
  assert.equal(result.status, 0, result.stderr);
  const meta = JSON.parse(result.stdout);
  assert.equal(meta.type, 'sfx');
  assert.equal(meta.preset, 'success');
  assert.equal(meta.license_spdx, 'CC0-1.0');
  assert.ok(meta.duration_seconds > 0.7 && meta.duration_seconds < 1.6);
  assert.ok(meta.peak_dbfs <= -1 && meta.peak_dbfs >= -4, `peak ${meta.peak_dbfs}`);
  const info = parseWav(wav);
  assert.equal(info.channels, 2);
  assert.equal(info.sampleRate, 44100);
  assert.ok(fs.existsSync(join(tmp, 'sfx', 'sfx_success.sfx.json')));
  assert.ok(Array.isArray(meta.warnings));
  // If ffmpeg is absent the script must not claim an MP3 was produced.
  if (meta.mp3_path === null) assert.ok(meta.warnings.length >= 1);
  else assert.ok(fs.existsSync(meta.mp3_path));
});

function writeAssetFixture(dir, { wavSource }) {
  fs.mkdirSync(join(dir, 'project', 'fonts'), { recursive: true });
  fs.mkdirSync(join(dir, 'project', 'assets', 'audio'), { recursive: true });
  fs.mkdirSync(join(dir, 'licenses'), { recursive: true });
  fs.writeFileSync(join(dir, 'project', 'fonts', 'TestFont.ttf'), 'FAKE-TTF-FOR-TEST-ONLY');
  fs.writeFileSync(join(dir, 'licenses', 'OFL.txt'), "SIL OPEN FONT LICENSE Version 1.1\nCopyright fixture\n", 'utf8');
  fs.writeFileSync(join(dir, 'licenses', 'CC0.txt'), "CC0 1.0 Universal\nFixture license text\n", 'utf8');
  fs.copyFileSync(wavSource, join(dir, 'project', 'assets', 'audio', 'bgm.wav'));
  const loop = readJson(wavSource.replace(/\.wav$/, '.loop.json'));
  const manifest = {
    project: 'fixture-game',
    version: '1.0.0',
    assets: [
      {
        id: 'font-test', type: 'font', subtype: 'ui', path: 'project/fonts/TestFont.ttf',
        source: 'https://example.test/fonts/TestFont', author: 'Fixture', license_spdx: 'OFL-1.1',
        license_file: 'licenses/OFL.txt', commercial_use: true, modification_allowed: true,
        attribution: 'Test Font, OFL 1.1', sha256: sha256(join(dir, 'project', 'fonts', 'TestFont.ttf')),
        generated: false, notes: 'fixture only',
      },
      {
        id: 'bgm-test', type: 'audio', subtype: 'bgm', path: 'project/assets/audio/bgm.wav',
        source: 'generated by douyin-game-studio/scripts/generate_audio.py --preset playground --seed 3',
        author: 'Fixture authors', license_spdx: 'CC0-1.0', license_file: 'licenses/CC0.txt',
        commercial_use: true, modification_allowed: true, attribution: 'none required',
        sha256: sha256(join(dir, 'project', 'assets', 'audio', 'bgm.wav')), generated: true,
        duration_seconds: loop.duration_seconds, sample_rate: loop.sample_rate,
        loop: { start_sample: loop.loop_start_sample, end_sample: loop.loop_end_sample, sample_rate: loop.sample_rate },
        notes: 'fixture loop',
      },
    ],
  };
  const manifestPath = join(dir, 'asset-license-manifest.json');
  writeJson(manifestPath, manifest);
  return { manifestPath, manifest };
}

test('check_assets.py passes a valid font+BGM manifest and rejects license/hash/BGM/font violations', () => {
  const dir = join(tmp, 'asset-case');
  const { manifestPath, manifest } = writeAssetFixture(dir, { wavSource: join(tmp, 'bgm', 'bgm_playground.wav') });

  const okResult = runPython([CHECK, '--manifest', manifestPath, '--project-dir', dir, '--require-bgm', '--douyin-profile', '--json']);
  assert.equal(okResult.status, 0, okResult.stdout + okResult.stderr);
  const ok = JSON.parse(okResult.stdout);
  assert.equal(ok.ok, true);
  assert.equal(ok.summary.assets, 2);
  assert.equal(ok.summary.valid_bgm, 1);
  assert.equal(ok.errors.length, 0);

  // Forbidden NC font license.
  const ncManifest = structuredClone(manifest);
  ncManifest.assets[0].license_spdx = 'CC-BY-NC-4.0';
  const ncPath = join(dir, 'nc.json');
  writeJson(ncPath, ncManifest);
  const nc = runJson(CHECK, ['--manifest', ncPath, '--project-dir', dir, '--require-bgm'], 1);
  assert.ok(nc.errors.some((e) => e.code === 'FONT_LICENSE_NOT_ALLOWED'));

  // Custom "free commercial" font license is not open source.
  const customManifest = structuredClone(manifest);
  customManifest.assets[0].license_spdx = 'Free-Commercial';
  const customPath = join(dir, 'custom.json');
  writeJson(customPath, customManifest);
  const custom = runJson(CHECK, ['--manifest', customPath, '--project-dir', dir], 1);
  assert.ok(custom.errors.some((e) => e.code === 'FONT_LICENSE_NOT_ALLOWED'));

  // Missing license file.
  const missingLicense = structuredClone(manifest);
  missingLicense.assets[0].license_file = 'licenses/DOES-NOT-EXIST.txt';
  const missingLicensePath = join(dir, 'missing-license.json');
  writeJson(missingLicensePath, missingLicense);
  const ml = runJson(CHECK, ['--manifest', missingLicensePath, '--project-dir', dir], 1);
  assert.ok(ml.errors.some((e) => e.code === 'LICENSE_FILE_MISSING'));

  // Wrong hash.
  const badHash = structuredClone(manifest);
  badHash.assets[1].sha256 = '0'.repeat(64);
  const badHashPath = join(dir, 'bad-hash.json');
  writeJson(badHashPath, badHash);
  const bh = runJson(CHECK, ['--manifest', badHashPath, '--project-dir', dir], 1);
  assert.ok(bh.errors.some((e) => e.code === 'SHA256_MISMATCH'));

  // BGM required.
  const noBgm = structuredClone(manifest);
  noBgm.assets = noBgm.assets.filter((a) => a.subtype !== 'bgm');
  const noBgmPath = join(dir, 'no-bgm.json');
  writeJson(noBgmPath, noBgm);
  const ng = runJson(CHECK, ['--manifest', noBgmPath, '--project-dir', dir, '--require-bgm'], 1);
  assert.ok(ng.errors.some((e) => e.code === 'BGM_REQUIRED'));

  // WOFF2 in a Douyin package is rejected.
  const woffDir = join(dir, 'woff');
  fs.mkdirSync(join(woffDir, 'fonts'), { recursive: true });
  fs.mkdirSync(join(woffDir, 'licenses'), { recursive: true });
  fs.writeFileSync(join(woffDir, 'fonts', 'x.woff2'), 'FAKE-WOFF2');
  fs.writeFileSync(join(woffDir, 'licenses', 'OFL.txt'), 'SIL OPEN FONT LICENSE Version 1.1\n', 'utf8');
  const woffManifest = {
    project: 'woff-test', version: '1.0.0', assets: [{
      id: 'font-woff', type: 'font', path: 'fonts/x.woff2', source: 'https://example.test/font', author: 'Fixture',
      license_spdx: 'OFL-1.1', license_file: 'licenses/OFL.txt', commercial_use: true, modification_allowed: true,
      sha256: sha256(join(woffDir, 'fonts', 'x.woff2')), generated: false,
    }],
  };
  const woffPath = join(dir, 'woff.json');
  writeJson(woffPath, woffManifest);
  const wf = runJson(CHECK, ['--manifest', woffPath, '--project-dir', woffDir, '--douyin-profile'], 1);
  assert.ok(wf.errors.some((e) => e.code === 'FONT_WOFF2_DISALLOWED'));
});

test('audit_delivery.py passes a complete fixture, fingerprints the ZIP and reports failures', () => {
  const dir = join(tmp, 'delivery-case');
  fs.mkdirSync(join(dir, 'docs'), { recursive: true });
  fs.mkdirSync(join(dir, 'verification'), { recursive: true });
  fs.mkdirSync(join(dir, 'release', 'listing'), { recursive: true });
  fs.mkdirSync(join(dir, 'project', 'fonts'), { recursive: true });
  fs.mkdirSync(join(dir, 'project', 'assets', 'audio'), { recursive: true });
  fs.mkdirSync(join(dir, 'licensing'), { recursive: true });
  fs.mkdirSync(join(dir, 'licenses'), { recursive: true });
  fs.writeFileSync(join(dir, 'README.md'), '# Fixture game\n', 'utf8');
  fs.writeFileSync(join(dir, 'docs', 'design.md'), '# Design\nCore loop: click -> score -> replay.\n', 'utf8');
  fs.writeFileSync(join(dir, 'verification', 'acceptance-report.md'), '# Acceptance\nStatic fixture only.\n', 'utf8');
  fs.writeFileSync(join(dir, 'release', 'listing-copy.md'), '# Listing copy\nNot uploaded.\n', 'utf8');
  fs.writeFileSync(join(dir, 'project', 'index.html'), '<!doctype html><html><head><title>Fixture</title><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><canvas></canvas><script src="main.js"></script></body></html>', 'utf8');
  fs.writeFileSync(join(dir, 'release', 'listing', 'cover-mobile-9x16.png'), makePng(1080, 1920));
  fs.writeFileSync(join(dir, 'project', 'fonts', 'TestFont.ttf'), 'FAKE-TTF');
  fs.writeFileSync(join(dir, 'licenses', 'OFL.txt'), 'SIL OPEN FONT LICENSE Version 1.1\n', 'utf8');
  fs.writeFileSync(join(dir, 'licenses', 'CC0.txt'), 'CC0 1.0 Universal\n', 'utf8');
  fs.copyFileSync(join(tmp, 'bgm', 'bgm_playground.wav'), join(dir, 'project', 'assets', 'audio', 'bgm.wav'));
  const loop = readJson(join(tmp, 'bgm', 'bgm_playground.loop.json'));
  const manifest = {
    project: 'fixture-delivery', version: '1.0.0',
    assets: [
      { id: 'font-test', type: 'font', path: 'project/fonts/TestFont.ttf', source: 'https://example.test/font', author: 'Fixture', license_spdx: 'OFL-1.1', license_file: 'licenses/OFL.txt', commercial_use: true, modification_allowed: true, sha256: sha256(join(dir, 'project', 'fonts', 'TestFont.ttf')), generated: false },
      { id: 'bgm-test', type: 'audio', subtype: 'bgm', path: 'project/assets/audio/bgm.wav', source: 'generated by fixture', author: 'Fixture', license_spdx: 'CC0-1.0', license_file: 'licenses/CC0.txt', commercial_use: true, modification_allowed: true, sha256: sha256(join(dir, 'project', 'assets', 'audio', 'bgm.wav')), generated: true, duration_seconds: loop.duration_seconds, sample_rate: loop.sample_rate, loop: { start_sample: loop.loop_start_sample, end_sample: loop.loop_end_sample, sample_rate: loop.sample_rate } },
    ],
  };
  writeJson(join(dir, 'licensing', 'asset-license-manifest.json'), manifest);

  const zipPath = join(dir, 'release', 'fixture-game-douyin.zip');
  const zipCode = "import sys,zipfile; z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED); z.writestr('index.html','<!doctype html><title>fixture</title>'); z.writestr('main.js','console.log(1);'); z.close()";
  assert.equal(runPython(['-c', zipCode, zipPath]).status, 0);

  const args = [AUDIT, dir, '--zip', 'release/fixture-game-douyin.zip', '--cover', 'release/listing/cover-mobile-9x16.png', '--manifest', 'licensing/asset-license-manifest.json', '--require-docs', '--require-cover', '--require-bgm', '--json'];
  const r = runPython(args);
  assert.equal(r.status, 0, r.stdout + r.stderr);
  const ok = JSON.parse(r.stdout);
  assert.equal(ok.ok, true);
  assert.equal(ok.errors.length, 0);
  assert.equal(ok.cover.width, 1080);
  assert.equal(ok.cover.height, 1920);
  assert.equal(ok.zip.sha256, sha256(zipPath));
  assert.equal(ok.zip.entries, 2);
  assert.equal(ok.asset_manifest.ok, true);
  assert.equal(ok.documents.readme, 'README.md');
  assert.equal(ok.documents.design, 'docs/design.md');

  // Missing cover is an error when required.
  const missingCover = runPython([AUDIT, dir, '--cover', 'release/listing/missing.png', '--require-cover', '--require-docs', '--json']);
  assert.equal(missingCover.status, 1);
  const mcv = JSON.parse(missingCover.stdout);
  assert.ok(mcv.errors.some((e) => e.code === 'COVER_MISSING'));

  // Corrupt ZIP is detected.
  fs.writeFileSync(join(dir, 'release', 'bad.zip'), 'not a zip');
  const badZip = runPython([AUDIT, dir, '--zip', 'release/bad.zip', '--cover', 'release/listing/cover-mobile-9x16.png', '--require-docs', '--require-cover', '--json']);
  assert.equal(badZip.status, 1);
  assert.ok(JSON.parse(badZip.stdout).errors.some((e) => e.code === 'ZIP_CORRUPT'));

  // Asset audit failure propagates.
  const badManifest = structuredClone(manifest);
  badManifest.assets[0].license_spdx = 'CC-BY-NC-4.0';
  const badManifestPath = join(dir, 'licensing', 'bad-manifest.json');
  writeJson(badManifestPath, badManifest);
  const badAssets = runPython([AUDIT, dir, '--cover', 'release/listing/cover-mobile-9x16.png', '--manifest', 'licensing/bad-manifest.json', '--require-cover', '--require-bgm', '--json']);
  assert.equal(badAssets.status, 1);
  assert.ok(JSON.parse(badAssets.stdout).errors.some((e) => e.code === 'ASSET_LICENSE_AUDIT_FAILED'));

  // Empty directory with required docs/cover fails with explicit codes.
  const emptyDir = join(tmp, 'empty-delivery');
  fs.mkdirSync(emptyDir, { recursive: true });
  const empty = runPython([AUDIT, emptyDir, '--require-docs', '--require-cover', '--json']);
  assert.equal(empty.status, 1);
  const emptyJson = JSON.parse(empty.stdout);
  assert.ok(emptyJson.errors.some((e) => e.code === 'DOC_README_MISSING'));
  assert.ok(emptyJson.errors.some((e) => e.code === 'COVER_MISSING'));
});
