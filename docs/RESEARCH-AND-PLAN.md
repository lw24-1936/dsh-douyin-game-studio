# 调研、架构与开发规划

日期：2026-12-31。目标：把此前抖音小站游戏的开发/验收经验，加上 GitHub 上游游戏与音乐 Agent Skill 调研，整理成一个可安装的 DSH 插件项目和可移植 Skill 目录，覆盖完整开发与测试流程，并强制纳入 **BGM** 与 **开源免费商用字体** 要求。

## 1. 调研结论摘要

完整来源、Star/许可证快照、采用/不采用明细见 [upstream-research.md](../skills/douyin-game-studio/references/upstream-research.md)。要点：

| 观察 | 对本项目的影响 |
| --- | --- |
| `awesome-gamedev-agent-skills`（Apache-2.0，19.7k★）有 router + Game Loop + 分层游戏学科（playtest、audio、UI、关卡、文档） | 采用单一入口按需路由、3/8/16/32 轮迭代预算、before→input→after 真实试玩证据、音频总线/响度/动态音乐方法；不搬运 82 个引擎专项 |
| `Whaocaii/ai-game-skills`（MIT，24 个）强调数值编排、QTE H5 全链路、反自动成功、冻结规格与构建哈希 | 采用“可观察结果 + 单一配置真值 + 可执行平衡模型/边界案例”；测试分层和构建指纹写入门禁；不采用其题材模板或全局魔法数值 |
| `Yuki001/game-dev-skills`（**无许可证**）包含架构、平衡分析、设计评审、图像规则 | 仅借鉴公开的方法思路（可执行模型、模型保真 vs 参数适配、证据等级）；**不复制任何正文/模板/脚本** |
| `FishCityBee/indie-game-development-skill`（MIT，12 个）有 PM 门禁、`game-audio`、QA、发布 | 采用阶段/范围/交接、音频事件和状态表、S0–S3、证据与结论分离、无工具时只交任务不虚构音频；不照搬 12 个独立角色 |
| `skills-repo/indie-game-developer`（MIT）采用 L1–L5 渐进披露与确定性资源脚本 | 采用“入口 → reference → 模板 → 脚本”的渐进披露与确定性检查；不采用其 Steam/像素美术部分 |
| `owoevan-dev/music-skill`（MIT，544★）是本地作曲/编曲/混音系统：写谱→检查→渲染→分析，循环/分层/格式交付，无音频生成模型 | 采用游戏循环接缝五维、竖分层/横切换、stinger、目标 LUFS/峰值与交付核对；作为可选上游：已安装才使用，不捆绑 4–15 GB 音色库；另提供自带原创合成器作为默认回退 |
| `music-composition-skills`（MIT）的 ARR-SPEC；`wish-motion/skills`（MIT）的 CC0 真乐器；`claude-ai-music-skills`（CC0）的 Suno 提示链路 | 采用“一份音乐规格多处复用”和“每个采样来源/许可单独登记”；不默认依赖外部歌曲生成模型或账号 |
| 官方 `douyin-interact-bridge-skill` 与项目实测 | 平台命令/容器/上传以官方为准；本项目记录并规避可见预览的 `package` 下载坑，验收坚持双 DPR 无头自检 + 独立详情冷启动 + 看图 |
| 字体许可调研 | OFL 字体（Noto Sans SC、ZCOOL KuaiLe、Smiley Sans、LXGW WenKai、Source Han Sans）可核验且可商用；**阿里巴巴普惠体 3.0 是自定义免费商用许可，不是开源许可且限制修改/转换，子集化有额外合规风险**，因此不纳入默认白名单 |

## 2. 交付结构决策

### 2.1 单一真源 + 双交付入口

```text
skill-work/
├─ dsh-douyin-game-studio/         # DSH Host 插件项目（npm package + bundle）
│  ├─ lib/index.js                 # 读取 SKILL.md 并注册 bundled skill
│  ├─ cordis.patch.yml / locale/ / icon.svg / docs/
│  ├─ skills/douyin-game-studio/   # 可移植 Skill 的单一真源
│  ├─ scripts/export-skill.mjs     # 导出/校验同步
│  └─ test/
└─ douyin-game-studio-skill/       # 导出的独立 Skill 目录（由 export-skill 生成）
```

- 插件中的 `skills/douyin-game-studio/` 与独立 Skill 目录逐文件一致（哈希校验），避免“插件一份、宿主安装另一份”漂移。
- 插件注册 `resourceBase` 指向技能目录本身，因此 `references/…`、`scripts/…`、`assets/…` 的相对链接在 DSH 与独立 Skill 中语义一致。
- 不修改旧的 `douyin-html5-game-studio-skill/` 或现有插件；新包独立版本 1.0.0。

### 2.2 DSH Host 插件最小实现

- `package.json`：`dsh.bundle.patch`、`exports`（`.`、`./locale/*.json`、`./icon`、`./package.json`）、`files`、`engines.dsh: ^0.4.0-rc.2`（读取运行实例 `Runtime.getVersion` 得到 0.4.0-rc.2）；`engines.node >=20`。
- `lib/index.js`：Host-only、零运行时依赖；`inject = ['skills']`；`apply(ctx, config)` 读取 `SKILL.md` frontmatter（解析 name/description/metadata）并调用 `ctx.skills.register`；支持 `config.enabled=false`；资源缺失只告警不崩 profile；返回清理函数。
- `cordis.patch.yml`：插入一条 id/name 为 `dsh-douyin-game-studio` 的行。
- 展示：`locale/zh.json` + `locale/en.json` 的 `meta.title/description/detail`，`docs/DETAIL.md`，原创 `icon.svg`（36×36，无外部素材、无脚本/字体内嵌）。
- **不安装到当前 profile**：用户只要求新增项目与 Skill，测试通过 mock ctx/Node 测试验证注册契约，不改写桌面 profile。

## 3. 技能包内容设计

### 3.1 入口 `SKILL.md`

- 说明权威顺序（宿主工作流 > 官方平台 Skill/CLI > 本技能）与适用/不适用；
- 路由表把 7 类任务映射到 8 份参考与模板/脚本，强调按需加载；
- 列出 8 条 P0 红线（可玩闭环、证据绑定版本、官方无头验收、开源字体白名单、音频授权与运行时预渲染、上传/投稿分开授权、最终包不静默修改、不制造通过）；
- 8 阶段流程（0 接管/定界 → 1 玩法 → 2 技术切片 → 3 内容打磨 → 4 音频/素材合规 → 5 分层验证 → 6 上架/交付 → 7 交接/发布）与每阶段最小产出/门禁；
- 规定最终汇报格式。

### 3.2 参考规程（按需加载）

1. `upstream-research.md`：来源快照、许可证、采用/不采用、更新方法。
2. `game-lifecycle.md`：接管、可观察玩法、Game Loop 预算、架构（纯逻辑/布局/场景分离）、关卡与数值、手感、变更控制。
3. `testing-and-qa.md`：L0–L7 测试层级、证据契约、官方 CLI 自检命令形态、反自动成功、S0–S3、硬停触发器和五栏阻塞报告。
4. `audio-and-music.md`：音频简报、BGM 状态图、music-skill 衔接、自带合成器、总线/音量/ducking/响度、循环接缝、接入示例、验收。
5. `fonts-and-asset-licenses.md`：字体白名单及官方来源、OFL 注意、阿里巴巴普惠体合规边界、素材许可/provenance、清单格式、检查脚本。
6. `douyin-xiaozhan.md`：双场景、Feed/详情规则、安全区、输入、首帧、包体、音频/字体约束、官方 CLI 流程、上传/投稿边界。
7. `pitfalls.md`：真实项目踩坑（可见预览 package.zip/CORS、端口占用、包体自伤、字体风险、宣传事实错误、工具链操作）。
8. `release-and-cover.md`：交付集目录、1080×1920 封面规则/制作/验收、上架文案、可选视频规格、最终审计、摘要格式。

### 3.3 模板

`design-brief.md`、`technical-spec.md`、`test-plan.md`、`audio-brief.md`、`asset-license-manifest.json`、`cover-brief.md`、`release-copy.md`、`project-status.json`。每个模板都要求可验证字段/证据路径/未覆盖项，避免“文档完成 = 游戏完成”。

### 3.4 确定性脚本（原创实现）

| 脚本 | 设计 | 测试 |
| --- | --- | --- |
| `generate_audio.py` | 纯标准库；三个 BGM 预设 + 六个 SFX 预设；BGM 循环缓冲把尾音折回开头，输出 WAV + `.loop.json`；可选用 ffmpeg 转 MP3（缺失则保留 WAV 并报告 warning）；原创无采样，输出可按 CC0 登记 | 生成 2 小节多小节 WAV，校验 RIFF/WAVE 头、44.1 kHz/2ch/16-bit、样本长度、循环 metadata、峰值不超 0 dBFS、SFX one-shot；`list` 可运行 |
| `check_assets.py` | 依赖白名单：字体仅 `OFL-1.1/Apache-2.0/MIT/CC0-1.0/BSD-3-Clause`，其他允许 CC-BY（含 ShareAlike 警告）；校验 ID 唯一、类型、必填字段、许可证文件存在非空、路径无逃逸、SHA-256 一致；BGM 数量和 `loop` 采样范围；抖音 profile 禁止 `.woff2` | 通过 fixture、NC/自定义字体拒绝、许可证缺失、哈希错误、缺 BGM、`.woff2` 拒绝、错误 JSON |
| `audit_delivery.py` | 文档发现（README/设计/测试/上架文案）、HTML 入口 title/viewport/script 提示、封面格式/尺寸/9:16/大小、ZIP 完整性与路径安全/交付物残留警告、调用 `check_assets.py`；只做静态 smoke check 并明确说明范围 | 完整 fixture 通过、缺封面/缺文档失败、错 ZIP 失败、清单失败传播、输出 JSON/退出码 |

脚本都使用 UTF-8 输出、非零退出码明确区分验证失败（1）与用法/环境错误（2）；不访问网络、不执行上传。

## 4. 测试与验收计划

### 4.1 自动化测试（`node --test test/*.test.mjs`）

- `plugin.test.mjs`：包 manifest 字段与 `engines.dsh`；exports/locale/icon 存在；`name/inject/SKILL_SPEC`；用 mock `skills.register` 断言只注册 1 个 skill、`source: 'bundled'`、`invocation` 双 true、`resourceBase` 正确、description/content 含关键触发器与红线；`config.enabled=false` 不注册；缺少 skills 服务不抛错；`RESOURCE_FILES` 全部存在且 SKILL.md 引用相关参考/脚本/模板；frontmatter 解析测试；SKILL.md 中声明的资源清单与实际目录一致。
- `scripts.test.mjs`：`generate_audio.py` BGM/SFX 和 `list`；`check_assets.py` 的正/反 fixture；`audit_delivery.py` 的正/反 fixture；检查无网络依赖。
- `export`：运行 `npm run export:skill` 后 `--check` 必须通过；测试或 verify 阶段覆盖。

### 4.2 静态/打包检查

- `node --check lib/index.js scripts/export-skill.mjs`
- `python -m py_compile` 三个脚本
- `python -m json.tool` 校验 package/locale/template JSON
- 检查图标 SVG 可解析、大小 <256 KiB、无 `<script>`/`<image>`/`<text>`/`style` 等。
- `npm pack --dry-run --json` 检查发布包包含 lib/skills/references/scripts/docs/locale/icon/LICENSE，排除测试与临时文件（可选；不实际发布）。
- 检查 `package.json` version、CHANGELOG、skill frontmatter version/language 一致。

### 4.3 人工/契约核验

- 用真实 DSH `Runtime.getVersion` 核对 `engines.dsh`（已得 0.4.0-rc.2）。
- 参照现有 `dsh-frontend-page-craft` / `dsh-agent-prompts` 的 `skills.register` 契约与展示资源布局。
- 不执行 `plugin_manager` 安装/启用；最终报告如实说明未装入 profile、未验证实际 DSH UI 展示与图标渲染（需用户安装后确认）。

## 5. 需求到实现的映射

| 用户要求 | 实现位置 | 验收方式 |
| --- | --- | --- |
| 将开发抖音小站游戏的经验汇总为插件和 Skill | `dsh-douyin-game-studio`、`skills/douyin-game-studio/`、导出 `douyin-game-studio-skill/` | 插件注册测试、资源完整性测试、export 哈希一致 |
| 在 `skill-work` 新增插件项目和 Skill 目录 | 两个顶层目录（见 §2.1） | 目录存在、导出校验通过 |
| 先查 GitHub 小游戏 Skill 并分析借鉴 | `references/upstream-research.md`、本文件 §1 | 记录 8+ 仓库、Star/许可证/采用/不采用/日期 |
| 完整开发与测试流程 | `SKILL.md` 8 阶段、`game-lifecycle.md`、`testing-and-qa.md`、模板、`audit_delivery.py` | 路由/红线测试、审计脚本正反测试 |
| 添加游戏背景音乐 | `audio-and-music.md`、`audio-brief.md`、`generate_audio.py`、`check_assets.py --require-bgm`、music-skill 衔接说明 | 音频生成测试、WAV/metadata 校验、BGM 清单检查 |
| 字体必须开源免费可商用 | `fonts-and-asset-licenses.md` 白名单/来源/许可证要求；`check_assets.py` 强制；清单模板 | 字体白名单/缺许可证/非白名单测试 |
| 借鉴 `owoevan-dev/music-skill` 等音乐 Skill | 调研表、`audio-and-music.md` 的 music-skill 路线、循环/分层/交付方法 | 记录来源与不捆绑边界；未安装时不虚构调用 |

## 6. 风险与非目标

- **上游变化风险**：Star/许可证/平台规则会变化；快照日期与复核清单已写在参考文件中。无许可证仓库永远只借鉴方法、不复制文本/代码。
- **音频主观质量**：自带合成器提供技术正确、可循环的原创起点，不保证艺术质量；真实听感必须在目标设备人工试听，缺失就标 `not_measured`。
- **字体合规不是法律意见**：白名单和脚本降低风险，遇到版权/品牌复杂项目需人工复核。
- **平台工具/上传**：本插件不捆绑官方 CLI、不登录、不上传、不投稿；这些由官方 Skill 与用户在明确授权下完成。
- **非目标**：替代 Game-Anything/GA 工作流、支持 Steam/主机发行、打包 82 个引擎 Skill、集成在线歌曲生成模型或下载大型音色库。
