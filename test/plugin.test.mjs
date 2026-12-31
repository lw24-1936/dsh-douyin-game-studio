import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

import {
  apply,
  inject,
  name,
  parseFrontmatter,
  SKILL_SPEC,
  SKILL_ROOT,
  RESOURCE_FILES,
  SKILL_FILE,
  PACKAGE_ROOT,
} from '../lib/index.js';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const read = (rel) => readFileSync(join(ROOT, rel), 'utf8');
const exists = (rel) => existsSync(join(ROOT, rel));

function makeCtx(sink = {}) {
  return {
    logger: { warn: (...args) => sink.warnings?.push(args.join(' ')), info: () => {} },
    skills: {
      register(payload) {
        sink.payload = payload;
        sink.registered = (sink.registered || 0) + 1;
        return () => { sink.disposed = true; };
      },
    },
  };
}

test('bundle manifest and package identity are valid', () => {
  const pkg = JSON.parse(read('package.json'));
  assert.equal(pkg.name, 'dsh-douyin-game-studio');
  assert.equal(pkg.version, '1.0.0');
  assert.equal(pkg.type, 'module');
  assert.equal(pkg.main, 'lib/index.js');
  assert.equal(pkg.dsh.bundle.patch, './cordis.patch.yml');
  assert.equal(pkg.engines.dsh, '^0.4.0-rc.2');
  assert.match(pkg.engines.node, />=20/);
  assert.equal(pkg.exports['.'], './lib/index.js');
  assert.equal(pkg.exports['./icon'], './icon.svg');
  assert.equal(pkg.exports['./locale/*.json'], './locale/*.json');
  assert.equal(pkg.exports['./package.json'], './package.json');
  for (const rel of ['lib', 'skills', 'docs', 'locale', 'scripts', 'icon.svg', 'cordis.patch.yml', 'README.md', 'CHANGELOG.md', 'LICENSE']) {
    assert.ok(pkg.files.includes(rel), `package files missing ${rel}`);
  }
  assert.equal(exists('cordis.patch.yml'), true);
  assert.match(read('cordis.patch.yml'), /dsh-douyin-game-studio/);
});

test('exports the plugin identity and hard skills dependency', () => {
  assert.equal(name, 'dsh-douyin-game-studio');
  assert.deepEqual(inject, ['skills']);
  assert.equal(SKILL_SPEC.name, 'douyin-game-studio');
  assert.equal(SKILL_SPEC.file, 'SKILL.md');
  assert.equal(SKILL_ROOT, join(PACKAGE_ROOT, 'skills', 'douyin-game-studio'));
  assert.equal(SKILL_FILE, join(SKILL_ROOT, 'SKILL.md'));
});

test('registers exactly one bundled portable skill with resourceBase', () => {
  const sink = {};
  const dispose = apply(makeCtx(sink), {});
  assert.equal(sink.registered, 1);
  const skill = sink.payload;
  assert.ok(skill, 'skills.register was not called');
  assert.equal(skill.name, 'douyin-game-studio');
  assert.equal(skill.source, 'bundled');
  assert.equal(skill.invocation.modelInvocable, true);
  assert.equal(skill.invocation.userInvocable, true);
  assert.equal(skill.resourceBase.kind, 'directory');
  assert.equal(skill.resourceBase.path, SKILL_ROOT);
  assert.ok(skill.description.length > 120, 'description too short to trigger routing');
  for (const needle of ['抖音小站', 'BGM', '字体', '双 DPR', 'OFL', 'upload', 'publish']) {
    assert.match(skill.description, new RegExp(needle.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
  }
  assert.ok(skill.content.length > 2000);
  assert.ok(!skill.content.startsWith('---'), 'frontmatter must not be passed as skill content');
  for (const heading of ['路由表', '非协商红线', '标准流程', '完整开发与测试门禁']) {
    assert.ok(skill.content.includes(heading), `missing heading: ${heading}`);
  }
  assert.equal(skill.metadata.pack, 'dsh-douyin-game-studio');
  assert.equal(skill.metadata.version, '1.0.0');
  assert.equal(skill.metadata.hasAudio, true);
  assert.equal(skill.metadata.hasFontPolicy, true);
  assert.equal(skill.metadata.researchSnapshot, '2026-12-31');
  assert.equal(typeof dispose, 'function');
  dispose();
  assert.equal(sink.disposed, true);
});

test('config.enabled=false and missing skills service are safe no-ops', () => {
  const sink = {};
  const dispose = apply(makeCtx(sink), { enabled: false });
  assert.equal(sink.payload, undefined);
  assert.equal(typeof dispose, 'function');

  const warnings = [];
  const missing = {};
  const d2 = apply({ logger: { warn: (...a) => warnings.push(a.join(' ')) } }, {});
  assert.equal(typeof d2, 'function');
  assert.equal(warnings.some((w) => w.includes('skills')), true);
});

test('frontmatter parser handles description and nested metadata', () => {
  const sample = [
    '---',
    'name: douyin-game-studio',
    'description: 一段带：全角冒号的描述',
    'metadata:',
    '  version: 9.9.9',
    '  language: zh-CN',
    '---',
    '',
    '# Title',
    'Body text',
  ].join('\n');
  const parsed = parseFrontmatter(sample);
  assert.equal(parsed.meta.name, 'douyin-game-studio');
  assert.equal(parsed.meta.description, '一段带：全角冒号的描述');
  assert.equal(parsed.meta.metadata.version, '9.9.9');
  assert.equal(parsed.meta.metadata.language, 'zh-CN');
  assert.equal(parsed.body, '# Title\nBody text');
});

test('all declared skill files exist and every routed resource is referenced by SKILL.md', () => {
  for (const rel of RESOURCE_FILES) {
    assert.ok(exists(join('skills', 'douyin-game-studio', rel)), `missing skill resource: ${rel}`);
  }
  const content = readFileSync(SKILL_FILE, 'utf8');
  for (const rel of RESOURCE_FILES.filter((r) => r.startsWith('references/') || r.startsWith('scripts/') || r.startsWith('assets/'))) {
    assert.ok(content.includes(rel), `SKILL.md does not route to ${rel}`);
  }
});

test('skill content carries hard gates, audio route, font policy and release rules', () => {
  const content = readFileSync(SKILL_FILE, 'utf8');
  for (const needle of [
    '官方优先', '双 DPR', '真实触摸', 'report.errors', '独立详情冷启动',
    'OFL-1.1', 'Apache-2.0', 'CC0-1.0', '阿里巴巴普惠体 3.0', 'owoevan-dev/music-skill',
    'generate_audio.py', 'check_assets.py', 'audit_delivery.py', '1080×1920', 'upload', 'publish',
    '未投稿', '每个互动内容只投稿一次',
  ]) {
    assert.ok(content.includes(needle), `SKILL.md missing critical rule/token: ${needle}`);
  }
  const refs = [
    ['upstream-research.md', ['owoevan-dev/music-skill', 'Yuki001/game-dev-skills', 'Apache-2.0']],
    ['testing-and-qa.md', ['L0–L7', 'not_covered', '阻塞', '--dpr both']],
    ['audio-and-music.md', ['owoevan-dev/music-skill', '循环接缝', 'generate_audio.py', 'CC0']],
    ['fonts-and-asset-licenses.md', ['Noto Sans SC', 'ZCOOL KuaiLe', 'Smiley Sans', '阿里巴巴普惠体', 'OFL-1.1']],
    ['douyin-xiaozhan.md', ['Feed', '详情', 'safeArea', 'upload', 'publish']],
    ['release-and-cover.md', ['1080×1920', '3:4', 'audit_delivery.py']],
  ];
  for (const [rel, needles] of refs) {
    const text = readFileSync(join(SKILL_ROOT, 'references', rel), 'utf8');
    for (const needle of needles) assert.ok(text.includes(needle), `${rel} missing ${needle}`);
  }
});

test('templates, locales, docs, icon and license are present and valid', () => {
  const pkg = JSON.parse(read('package.json'));
  for (const rel of ['README.md', 'CHANGELOG.md', 'LICENSE', 'docs/DETAIL.md', 'docs/RESEARCH-AND-PLAN.md', 'icon.svg', 'locale/zh.json', 'locale/en.json', 'README.md']) {
    assert.ok(exists(rel), `missing plugin file: ${rel}`);
  }
  for (const rel of ['locale/zh.json', 'locale/en.json']) {
    const j = JSON.parse(read(rel));
    assert.ok(j.meta.title && j.meta.description && j.meta.detail);
    assert.equal(j.meta.detail, 'docs/DETAIL.md');
    assert.ok(exists(j.meta.detail));
  }
  for (const rel of [
    'assets/templates/asset-license-manifest.json',
    'assets/templates/project-status.json',
  ]) {
    const j = JSON.parse(readFileSync(join(SKILL_ROOT, rel), 'utf8'));
    assert.equal(typeof j, 'object');
  }
  const templates = RESOURCE_FILES.filter((r) => r.startsWith('assets/templates/'));
  assert.equal(templates.length, 8);
  assert.ok(exists(join('skills', 'douyin-game-studio', 'README.md')));
  assert.ok(exists(join('skills', 'douyin-game-studio', 'LICENSE')));
  assert.equal(read('LICENSE'), readFileSync(join(SKILL_ROOT, 'LICENSE'), 'utf8'));
  const icon = read('icon.svg');
  assert.ok(icon.trimStart().startsWith('<svg'));
  assert.ok(statSync(join(ROOT, 'icon.svg')).size < 256 * 1024);
  for (const bad of ['<script', '<image', '<foreignObject', '<text', '<style', 'onload=', 'onerror=']) {
    assert.ok(!icon.includes(bad), `icon contains disallowed token: ${bad}`);
  }
  assert.match(icon, /viewBox="0 0 36 36"/);
  assert.match(read('README.md'), /dsh-douyin-game-studio/);
  assert.match(read('docs/DETAIL.md'), /generate_audio\.py/);
});
