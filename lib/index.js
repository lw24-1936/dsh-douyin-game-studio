/**
 * dsh-douyin-game-studio — DSH Host bundle that registers the bundled
 * `douyin-game-studio` skill.
 *
 * Design:
 * - Host-only, zero runtime dependencies, hard-depends on the `skills` service.
 * - The portable skill lives in skills/douyin-game-studio/ with its own
 *   references/, scripts/ and assets/ so the same folder can be copied to
 *   other Agent Skill hosts without rewriting links.
 * - SKILL.md frontmatter is parsed at activation; missing resources are reported
 *   through the logger but do not crash the profile.
 */

import { existsSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const PACKAGE_ROOT = resolve(HERE, '..');
const SKILL_ROOT = join(PACKAGE_ROOT, 'skills', 'douyin-game-studio');
const SKILL_FILE = join(SKILL_ROOT, 'SKILL.md');
const SKILL_NAME = 'douyin-game-studio';
const DEFAULT_VERSION = '1.0.0';

/** Files expected inside the portable skill folder; also asserted by tests. */
const RESOURCE_FILES = [
  'SKILL.md',
  'README.md',
  'LICENSE',
  'references/upstream-research.md',
  'references/game-lifecycle.md',
  'references/testing-and-qa.md',
  'references/audio-and-music.md',
  'references/fonts-and-asset-licenses.md',
  'references/douyin-xiaozhan.md',
  'references/pitfalls.md',
  'references/release-and-cover.md',
  'scripts/generate_audio.py',
  'scripts/check_assets.py',
  'scripts/audit_delivery.py',
  'assets/templates/design-brief.md',
  'assets/templates/technical-spec.md',
  'assets/templates/test-plan.md',
  'assets/templates/audio-brief.md',
  'assets/templates/asset-license-manifest.json',
  'assets/templates/cover-brief.md',
  'assets/templates/release-copy.md',
  'assets/templates/project-status.json',
];

const SKILL_SPEC = {
  name: SKILL_NAME,
  file: 'SKILL.md',
  whenToUse:
    '用户要做/改造/修复/验收/测试/上架抖音小站互动内容或小游戏，或要补 BGM/SFX、检查字体与素材许可、生成竖版封面、准备发布包与上架文案时。',
};

/** Minimal frontmatter parser for the project's single-line frontmatter. */
export function parseFrontmatter(markdown) {
  const normalized = markdown.replace(/^\uFEFF/, '');
  if (!normalized.startsWith('---')) {
    return { meta: {}, body: normalized.trim() };
  }
  const firstNewline = normalized.indexOf('\n');
  if (firstNewline < 0) return { meta: {}, body: normalized.trim() };
  const end = normalized.indexOf('\n---', firstNewline);
  if (end < 0) return { meta: {}, body: normalized.trim() };
  const raw = normalized.slice(firstNewline + 1, end);
  const meta = {};
  let topKey = null;
  for (const line of raw.split(/\r?\n/)) {
    if (!line.trim()) continue;
    if (/^\s+/.test(line)) {
      // Nested metadata.* values are captured when present; other nested blocks are ignored.
      const nested = line.match(/^\s+([A-Za-z0-9_-]+):\s*(.*)$/);
      if (nested && topKey === 'metadata') {
        if (!meta.metadata || typeof meta.metadata !== 'object') meta.metadata = {};
        meta.metadata[nested[1]] = nested[2].replace(/^['"]|['"]$/g, '');
      }
      continue;
    }
    const m = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (!m) continue;
    topKey = m[1];
    const value = m[2].trim();
    meta[topKey] = value ? value.replace(/^['"]|['"]$/g, '') : {};
  }
  const body = normalized.slice(end + 4).replace(/^\s*\n/, '').trim();
  return { meta, body };
}

export const inject = ['skills'];

export function apply(ctx, config = {}) {
  const noop = () => {};
  if (config && typeof config === 'object' && config.enabled === false) {
    ctx?.logger?.info?.('[dsh-douyin-game-studio] config.enabled=false，技能未注册');
    return noop;
  }
  if (!ctx?.skills || typeof ctx.skills.register !== 'function') {
    ctx?.logger?.warn?.('[dsh-douyin-game-studio] skills 服务不可用，技能未注册');
    return noop;
  }

  let markdown;
  try {
    markdown = readFileSync(SKILL_FILE, 'utf8');
  } catch (error) {
    ctx.logger?.warn?.(`[dsh-douyin-game-studio] 读取 ${SKILL_SPEC.file} 失败：${error.message}；技能未注册`);
    return noop;
  }
  const { meta, body } = parseFrontmatter(markdown);
  if (meta.name !== SKILL_NAME || !meta.description || !body) {
    ctx.logger?.warn?.('[dsh-douyin-game-studio] SKILL.md frontmatter 缺少有效 name/description 或正文为空；技能未注册');
    return noop;
  }

  const missing = RESOURCE_FILES.filter((rel) => !existsSync(join(SKILL_ROOT, rel)));
  if (missing.length) {
    ctx.logger?.warn?.(`[dsh-douyin-game-studio] 缺少随技能文件：${missing.join(', ')}`);
  }
  if (!existsSync(SKILL_ROOT)) return noop;

  const dispose = ctx.skills.register({
    name: SKILL_NAME,
    description: meta.description,
    whenToUse: SKILL_SPEC.whenToUse,
    content: body,
    source: 'bundled',
    invocation: { modelInvocable: true, userInvocable: true },
    resourceBase: { kind: 'directory', path: SKILL_ROOT },
    metadata: {
      pack: 'dsh-douyin-game-studio',
      version: typeof meta.metadata === 'object' ? meta.metadata.version || DEFAULT_VERSION : DEFAULT_VERSION,
      kind: 'game-development',
      language: typeof meta.metadata === 'object' ? meta.metadata.language || 'zh-CN' : 'zh-CN',
      researchSnapshot: typeof meta.metadata === 'object' ? meta.metadata.research_snapshot || '2026-12-31' : '2026-12-31',
      hasAudio: true,
      hasFontPolicy: true,
      files: RESOURCE_FILES.length,
    },
  });

  return () => {
    try {
      if (typeof dispose === 'function') dispose();
      else if (dispose && typeof dispose.dispose === 'function') dispose.dispose();
    } catch {
      // Cleanup must not break teardown of other resources.
    }
  };
}

const name = 'dsh-douyin-game-studio';

export { name, SKILL_SPEC, SKILL_ROOT, RESOURCE_FILES, PACKAGE_ROOT, SKILL_FILE };
