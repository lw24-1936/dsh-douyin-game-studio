<p align="center">
  <img src="icon.svg" width="104" height="104" alt="抖音小站游戏工坊图标：带星芒的手柄">
</p>

<h1 align="center">抖音小站游戏工坊</h1>

<p align="center"><strong>dsh-douyin-game-studio</strong> · DeepSeek Harness 技能插件<br>把一句“做个抖音小站小游戏”，推进成<strong>可玩、可验证、可交付</strong>的作品。</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-ff9f4a.svg"></a>
  <img alt="Node.js 20 or newer" src="https://img.shields.io/badge/Node.js-20%2B-5fa04e.svg">
  <img alt="DSH ^0.4.0-rc.2" src="https://img.shields.io/badge/DSH-%5E0.4.0--rc.2-0e3332.svg">
  <img alt="Python 3.10+ for scripts" src="https://img.shields.io/badge/Python-3.10%2B%20for%20scripts-3776ab.svg">
</p>

<p align="center">
  <a href="docs/DETAIL.md">插件详情</a> ·
  <a href="skills/douyin-game-studio/SKILL.md">Skill 入口</a> ·
  <a href="docs/RESEARCH-AND-PLAN.md">调研与规划</a> ·
  <a href="docs/RESEARCH-AND-PLAN.md#1-调研结论摘要">上游调研摘要</a>
</p>

---

> 面向 DeepSeek Harness 的 **Host-only 技能插件**：以当前官方 `douyin-interact-bridge-skill` 与 CLI 为平台权威，把抖音小站互动内容从玩法设计、可玩实现、数值关卡、BGM/SFX、开源字体与素材合规，一直推进到双 DPR 无头验收、竖版封面与上架交付。内置原创音频合成、素材授权检查与交付审计三个确定性脚本，以及 8 份参考规程、8 份工程模板。

## 目录

- [为什么是它](#为什么是它)
- [核心能力](#核心能力)
- [快速开始](#快速开始)
- [使用示例](#使用示例)
- [工作流与门禁](#工作流与门禁)
- [分层测试](#分层测试)
- [内置脚本](#内置脚本)
- [字体与音频合规](#字体与音频合规)
- [仓库结构](#仓库结构)
- [调研与设计依据](#调研与设计依据)
- [开发与验证](#开发与验证)
- [已知限制](#已知限制)
- [参与贡献](#参与贡献)
- [许可与致谢](#许可与致谢)

## 为什么是它

把 H5 小游戏“跑起来”不稀缺，难的是让它**真正可以交付**。常见问题几乎都出现在“实现之后”：

1. **设计停在口号**：玩法目标不可测，范围失控，做到一半才发现核心循环没有反复玩的理由。
2. **验收靠“看起来能跑”**：拿单测当玩法、拿截图当交互、拿可见预览当官方验收；真问题留在真机或平台包里。
3. **音画素材来源失控**：BGM 是网上随手找的，字体写着“免费下载”；没有许可证、没有来源、没有 SHA-256，发布前才发现风险。
4. **发布物不完整**：代码能跑，但缺封面、README、上架文案、验收总结、ZIP 指纹与未覆盖项，最后靠记忆拼材料。

这个插件把经验收束成三条主线：

- **流程线**：8 个阶段、每阶段最小产出与门禁；先可玩闭环，再扩内容与打磨。
- **证据线**：L0–L7 分层验证；官方双 DPR 无头自检、独立详情冷启动、截图/音频/授权/归档各有明确证明边界。
- **合规线**：只用开源免费商用字体并保存许可证；BGM/SFX 每个文件可追溯；未获用户授权绝不自动上传或投稿。

## 核心能力

| 能力 | 它替你做什么 | 入口 |
| --- | --- | --- |
| **全生命周期** | 接管/定界 → 玩法简报 → 技术切片 → 内容与手感 → 音频素材 → 分层验证 → 上架交付 → 授权发布；带 Game Loop 3/8/16/32 轮预算与变更控制 | [SKILL.md](skills/douyin-game-studio/SKILL.md)、[game-lifecycle.md](skills/douyin-game-studio/references/game-lifecycle.md) |
| **测试与证据** | 纯逻辑/布局测试、官方 `check`/`pack`、`--dpr both` 真实输入自检、独立详情冷启动、ZIP 指纹复验；S0–S3 缺陷、硬停与五栏阻塞报告 | [testing-and-qa.md](skills/douyin-game-studio/references/testing-and-qa.md)、[test-plan.md](skills/douyin-game-studio/assets/templates/test-plan.md) |
| **背景音乐与音效** | 音频简报、BGM 状态图、循环接缝/竖分层/横切换、混音与接入；内置零依赖原创合成器；可选衔接 `owoevan-dev/music-skill` | [audio-and-music.md](skills/douyin-game-studio/references/audio-and-music.md)、[generate_audio.py](skills/douyin-game-studio/scripts/generate_audio.py) |
| **开源字体与素材合规** | 默认仅接受 `OFL-1.1`/`Apache-2.0`/`MIT`/`CC0-1.0`/`BSD-3-Clause`；保存许可证原文、来源与哈希；拒绝 NC/ND、未知与自定义“免费商用”字体 | [fonts-and-asset-licenses.md](skills/douyin-game-studio/references/fonts-and-asset-licenses.md)、[check_assets.py](skills/douyin-game-studio/scripts/check_assets.py) |
| **封面与交付物** | 1080×1920 竖版封面、3:4 裁切安全区、上架文案、README/验收摘要、素材清单与最终静态审计 | [release-and-cover.md](skills/douyin-game-studio/references/release-and-cover.md)、[audit_delivery.py](skills/douyin-game-studio/scripts/audit_delivery.py) |
| **平台权威与踩坑** | 不复制会过期的平台命令：以官方 Skill/CLI 为准；记录可见预览 `package.zip` 下载/CORS、端口占用、包体自伤等真实经验 | [douyin-xiaozhan.md](skills/douyin-game-studio/references/douyin-xiaozhan.md)、[pitfalls.md](skills/douyin-game-studio/references/pitfalls.md) |
| **上游调研** | 2026-12-31 核查 6 个指定仓库 + 3 个补充音乐仓库；记录 Star、许可证、采用/拒绝边界与更新方法 | [upstream-research.md](skills/douyin-game-studio/references/upstream-research.md)、[RESEARCH-AND-PLAN.md](docs/RESEARCH-AND-PLAN.md) |

**内置规模**：8 个阶段 · 8 份参考规程 · 8 份工程模板 · 3 个 Python 脚本 · 3 套 BGM 预设 + 6 个 SFX 预设 · 12 项自动化测试。

## 快速开始

### 环境要求

- **DeepSeek Harness**：`^0.4.0-rc.2`（已在 0.4.0-rc.2 核对）。
- **Node.js** ≥ 20：用于插件加载、导出脚本与自动化测试。
- **Python** ≥ 3.10：仅运行音频生成/素材检查/交付审计脚本时需要；三个脚本只依赖标准库，`--mp3` 可选使用 `ffmpeg`。

### 安装插件

在 DSH 会话中通过 `plugin_manager` 安装（GitHub 仓库或本地目录）：

```text
plugin_manager { action: "install_bundle", target: "github:lw24-1936/dsh-douyin-game-studio" }
plugin_manager { action: "install_bundle", target: "E:\\path\\to\\dsh-douyin-game-studio" }
```

或使用本机 DSH CLI（Windows Desktop 示例）：

```powershell
& "D:\Program Files\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd" `
  plugin --profile desktop add git+https://github.com/lw24-1936/dsh-douyin-game-studio.git
```

本地开发可直接链接目录：

```powershell
& "D:\Program Files\DeepSeek Harness\resources\runtime\cli\bin\dsh.cmd" `
  plugin --profile desktop add "link:<本目录绝对路径>"
```

也可以打开 **Plugins → Add plugin**，直接选择本地插件目录。启用后，DSH 技能列表会出现 `douyin-game-studio`；不同 DSH 版本的安装命令名称以 `dsh plugin --help` 或 Plugins 页面为准。本插件安装后自动注册技能，不修改其他插件或预设。

### 调用技能

安装后直接描述任务即可自动路由；也可显式点名：

```text
用 douyin-game-studio 设计并实现一个一分钟内能反复玩的抖音小站互动内容，先交付可玩版本。
```

技能以平台官方要求为准：**不会因为加载了技能就自动登录、上传或投稿**；本地制作完成会停在可玩验证与交付包，只有你明确要求时才继续上传/发布。

### 导出独立 Skill（不使用 DSH 时）

插件内 `skills/douyin-game-studio/` 是可移植 Skill 的单一真源。导出副本并校验哈希：

```powershell
node scripts/export-skill.mjs
node scripts/export-skill.mjs --check
```

产物位于仓库同级的 `douyin-game-studio-skill/`（22 个文件，含 `SKILL.md`、`references/`、`scripts/` 与 `assets/`）。把它完整复制到其他 Agent Skill 宿主（如 `.agents/skills/douyin-game-studio/`）即可；不要手改导出目录，改动请回到插件内真源后重新导出。

## 使用示例

| 你想做什么 | 可以直接这样说 | 技能会落到 |
| --- | --- | --- |
| 从想法做新作品 | “用 douyin-game-studio 做一个 60 秒内能反复玩的反应类抖音小站互动内容；先出玩法简报与可玩切片，不要直接开写。” | 玩法简报 → 技术切片 → 真实试玩 → 项目文件与验证证据 |
| 补音乐和音效 | “为已有 Canvas 2D 游戏补一条轻快的循环 BGM 和成功/失败/点击音效，要求可追溯授权。” | 音频简报 → 原创合成或 music-skill → 接入 → 循环/静音测试 → 授权清单 |
| 检查字体与素材 | “检查这个项目的字体能不能商用，并把所有素材登记到清单。” | 字体白名单核对 → 许可证快照 → `asset-license-manifest.json` → `check_assets.py` |
| 做验收 | “对这个准备发布的 ZIP 做完整验收：真实输入、双 DPR、独立详情冷启动，最后交付报告。” | 官方 `check`/`pack` → 官方无头自检 → 查看截图 → 验收报告与未覆盖项 |
| 做封面和上架文案 | “给这个作品做一张竖版封面和上架文案，不要做其它尺寸。” | 1080×1920 封面 → 查看大图与缩略图 → 文案与发布包 → `audit_delivery.py` |

真实示例：本项目团队在《怪兽跷跷板》中把纯逻辑/布局测试（86 项）、官方 check/pack、双 DPR 操作流（58 步、116 次执行）、独立冷启动、1080×1920 封面与结论审计收束成同一套证据链；技能中的门禁与排障记录即来自这类实际交付。

## 工作流与门禁

```mermaid
flowchart LR
  A["0 接管与定界"] --> B["1 玩法与范围"] --> C["2 技术设计与切片"] --> D["3 内容与打磨"]
  D --> E["4 音频与素材合规"] --> F["5 分层验证"] --> G["6 上架与交付"] --> H["7 交接与发布"]
```

| 阶段 | 最小产出 | 通过门禁 |
| --- | --- | --- |
| **0 接管与定界** | `project-status.json`、现状摘要 | 明确保留/不改范围；不覆盖旧版本 |
| **1 玩法与范围** | `design-brief.md`（核心循环、控制、胜负、局时、范围、假设） | 一句话可玩目标；Feed 1–3 次点按可试玩；可观察验收 |
| **2 技术设计与切片** | `technical-spec.md`、最小可运行原型、纯逻辑测试入口 | 开始→操作→反馈→结束→重开闭环成立 |
| **3 内容与打磨** | 关卡表/参考解、存档、反馈与手感、试玩记录 | 正常/失败/重开/相邻状态回归通过；Game Loop 有记录 |
| **4 音频与素材合规** | `audio-brief.md`、BGM/SFX 文件与 sidecar、`asset-license-manifest.json` | `check_assets.py --require-bgm` 0 错；字体/音频可追溯 |
| **5 分层验证** | `test-plan.md` 实际结果、官方报告、截图证据 | 逻辑/布局/官方 `check`/双 DPR 自检/冷启动/看图；`report.errors=0` |
| **6 上架与交付** | README、验收报告、最终总结、竖版封面、release ZIP、文案 | `audit_delivery.py` 0 错；封面亲自查看；ZIP 指纹已记录 |
| **7 交接与发布** | 预览/交付说明、真实限制、下一步 | 上传/投稿均有明确授权与版本确认；不把“已上传”说成“已发布” |

核心规则是 **“证据必须绑定版本”**：截图只证明画面，单测只证明规则，官方无头自检只覆盖已执行用例，模拟器通过不等于抖音真机通过。任何断言都必须指出构建指纹、环境、操作、预期/实际结果和证据路径。

## 分层测试

| 层级 | 做什么 | 能证明 | 不能证明 |
| --- | --- | --- | --- |
| **L0 静态** | 语法/类型/格式/资源引用；官方 `check --json` | 包结构与明显错误 | 能玩、画面、真机 |
| **L1 纯逻辑** | 无 DOM 引擎：规则、边界、计分、存档合并、固定 seed、关卡可解性 | 规则结果可复现 | 浏览器输入/布局/加载 |
| **L2 布局/数据** | 不同视口与安全区下命中盒/按钮尺寸；批量关卡配置约束 | 布局函数和关卡数据一致 | 真实触摸、视觉美观 |
| **L3 官方打包** | 官方 `pack --json`；主/分包、资源限制；最终 ZIP 哈希 | 产物格式、包体、可打包 | 玩法与体验 |
| **L4 真实输入自检** | 官方无头自检：`--actions`、`--dpr both`、`--evidence`、Feed↔详情往返、真实 touch | 入口、操作、状态、场景、DPR、错误链路 | 真实抖音宿主与长时体验 |
| **L5 独立冷启动** | 同一构建 `--scene detail` 无头自检 | 从详情直接进入也能玩 | Feed 内全部细节（由 L4 覆盖） |
| **L6 图像/音频/性能/授权** | 亲自查看关键截图和封面；循环/静音/并发；启动性能；`check_assets.py` | 画面可读、音频与授权、预算证据 | 真机性能上限、真机音色、法律结论 |
| **L7 归档复验** | ZIP/解包/哈希复验与已测版本对齐 | 交付物就是已验证构建 | 未覆盖的真实环境差异 |

官方自检的核心命令形态（参数以当前 CLI `--help-json` 与官方 Skill 为准）：

```powershell
# 真实输入 + 双 DPR + 截图证据
douyin-interact-bridge-cli preview <zip或目录> --json --no-open --port 0 `
  --selftest-browser auto --scene feed --dpr both `
  --actions <actions.json> --evidence <新证据目录>

# 独立详情冷启动
douyin-interact-bridge-cli preview <同一zip或目录> --json --no-open --port 0 `
  --selftest-browser auto --scene detail --dpr both
```

通过标准不只是退出码 0：还要读 `ok`、`selftest`、`report.errors`、步骤状态、是否发生降级（touch→mouse、缺 DPR2）、是否真的产生状态变化，并亲自打开证据目录中的截图。完整规则、阻塞格式与硬停条件见 [testing-and-qa.md](skills/douyin-game-studio/references/testing-and-qa.md)。

## 内置脚本

三个脚本均位于 `skills/douyin-game-studio/scripts/`，只依赖 Python 标准库，不联网、不自动上传。

| 脚本 | 作用 | 退出码 |
| --- | --- | --- |
| [generate_audio.py](skills/douyin-game-studio/scripts/generate_audio.py) | 原创 BGM 循环 / SFX 合成；输出 44.1 kHz、16-bit、立体声 WAV 与 `.loop.json` / `.sfx.json` sidecar；可选 `--mp3`（需 ffmpeg） | 0 成功，2 参数/数值错误 |
| [check_assets.py](skills/douyin-game-studio/scripts/check_assets.py) | 校验素材清单：字体/素材 SPDX 白名单、商用标记、许可证文件、SHA-256、BGM 与循环样本范围、抖音包 `.woff2` 禁用等 | 0 通过，1 校验失败，2 清单不可读 |
| [audit_delivery.py](skills/douyin-game-studio/scripts/audit_delivery.py) | 静态交付审计：文档、游戏入口、竖版封面像素/大小、ZIP 完整性与路径安全、素材清单检查联动 | 0 通过，1 有错误，2 路径/用法错误 |

### 1. 生成原创 BGM / SFX

```powershell
$scripts = "skills/douyin-game-studio/scripts"

python "$scripts/generate_audio.py" list

# 8 小节循环 BGM（默认 BPM/调性按预设；可加 --bpm / --bars / --seed / --peak-db）
python "$scripts/generate_audio.py" bgm --preset playground --seed 7 `
  --out assets/audio/bgm_playground.wav

# 短音效
python "$scripts/generate_audio.py" sfx --preset success --out assets/audio/sfx_success.wav
```

| BGM 预设 | 默认速度/调性 | 气质 | 典型场景 |
| --- | --- | --- | --- |
| `playground` | 116 BPM / C major | 明亮、轻快、木琴感主奏 + 软垫 + 轻打击 | 休闲关卡、Feed 试玩 |
| `puzzle` | 84 BPM / F major-D minor 色彩 | 舒缓、留白较多、铃音与柔和脉冲 | 思考/摆放/解谜 |
| `festival` | 126 BPM / G major | 更饱满、四拍推进、亮色主奏 | 舞台、挑战关、结算前的热闹段落 |

SFX 预设：`click`、`bounce`、`success`、`fail`、`balance`、`alarm`。

- BGM 的尾音通过环形缓冲折回循环起点，sidecar 记录 `bpm`、`bars`、`loop_start_sample`、`loop_end_sample`、峰值/均方根、许可与来源；SFX 也写时长与峰值。
- 生成结果是**原创、可复现、可循环的起点**，不是“保证好听”的成品；交付前仍要在目标设备试听/调整。真实听感无法验证时标 `not_measured`。
- `--mp3` 在没有 ffmpeg 时保留 WAV 并在 JSON 里如实报告 `warnings`，不会假装转换成功。

### 2. 校验素材与字体授权

```powershell
python "$scripts/check_assets.py" `
  --manifest licensing/asset-license-manifest.json `
  --project-dir . --require-bgm --douyin-profile --json
```

- 字体仅接受 `OFL-1.1`、`Apache-2.0`、`MIT`、`CC0-1.0`、`BSD-3-Clause`；其他资产额外允许带署名的 CC-BY（ShareAlike 会给出复核警告）。
- 每个资产需要 `license_spdx`、`license_file`（存在且非空）、`commercial_use: true` 与来源；字体与 BGM 必须记录 SHA-256。
- `--require-bgm` 强制至少一条 `type=audio, subtype=bgm`；`--douyin-profile` 拒绝 `.woff2` 字体；BGM sidecar 可映射到 `loop.start_sample/end_sample`。模板见 [asset-license-manifest.json](skills/douyin-game-studio/assets/templates/asset-license-manifest.json)。

### 3. 审计交付目录

```powershell
python "$scripts/audit_delivery.py" . `
  --zip release/<game>-douyin.zip `
  --cover release/listing/cover-mobile-9x16.png `
  --manifest licensing/asset-license-manifest.json `
  --require-docs --require-cover --require-bgm --json
```

它会检查 README、设计说明、测试/验收报告、上架文案、游戏入口静态提示、封面像素尺寸/格式/9:16/大小、ZIP 完整性与安全路径，并调用 `check_assets.py` 检查素材清单。**它只是静态打包 smoke check**，不替代官方 `check`/`pack`、无头自检、人工看图/听音或法律意见。

## 字体与音频合规

### 开源免费商用字体白名单

| 字体 | 许可证 | 适合用途 | 官方来源 |
| --- | --- | --- | --- |
| **Noto Sans SC** | OFL-1.1 | 正文、UI、数字；多字重 | [Google Fonts](https://fonts.google.com/noto/specimen/Noto+Sans+SC) · [OFL.txt](https://github.com/google/fonts/blob/main/ofl/notosanssc/OFL.txt) |
| **ZCOOL KuaiLe**（站酷快乐体） | OFL-1.1 | 休闲/儿童/搞怪标题与按钮大字 | [Google Fonts](https://fonts.google.com/specimen/ZCOOL+KuaiLe) · [仓库](https://github.com/googlefonts/zcool-kuaile) |
| **Smiley Sans**（得意黑） | OFL-1.1 | 有速度感的标题、封面、宣传图 | [atelier-anchor/smiley-sans](https://github.com/atelier-anchor/smiley-sans) |
| **LXGW WenKai**（霞鹜文楷） | OFL-1.1 | 叙事、手写温度、轻量说明 | [lxgw/LxgwWenKai](https://github.com/lxgw/LxgwWenKai) |
| **Source Han Sans**（思源黑体） | OFL-1.1 | 大字符集、多字重 UI/正文 | [adobe-fonts/source-han-sans](https://github.com/adobe-fonts/source-han-sans) |

> [!IMPORTANT]
> **阿里巴巴普惠体 3.0 不在默认白名单中。** 它的法律声明允许免费商用，但是自定义许可、不是开源许可证，并明确限制修改/转换/反编译；字体子集化是否落入需要额外授权的范围存在不确定性。新项目请使用上表 OFL 字体；存量项目若要求严格开源，请更换字体并重新核对包体与截图。详见 [fonts-and-asset-licenses.md](skills/douyin-game-studio/references/fonts-and-asset-licenses.md)。

### BGM 路线与 music-skill

- **默认**：用自带的 [generate_audio.py](skills/douyin-game-studio/scripts/generate_audio.py) 生成原创循环与音效，无外部采样、无第三方依赖、结果可按 `CC0-1.0` 登记并保留参数种子。
- **精修/真实乐器**：若已经安装 [owoevan-dev/music-skill](https://github.com/owoevan-dev/music-skill)，按其“写谱 → 检查 → 渲染 → 混音 → 测量”流程制作；这是可选上游，不随本插件捆绑，也不自动下载其约 4–15 GB 音色库。其 `references/game-music.md` 的循环五维、竖分层、按小节切换与 stinger 方法已吸收进本技能。
- **外部素材**：优先 CC0；CC-BY 必须保留署名；不接受来源不明、NC/ND 或未授权采样。每个音频登记在 manifest，并在游戏内由真实事件触发、验证循环/静音/暂停/并发。

## 仓库结构

```text
dsh-douyin-game-studio/
├─ icon.svg                         原创图标：手柄 + 星芒（36×36 viewBox，无外部素材）
├─ package.json                     插件清单、exports、engines、验证脚本
├─ cordis.patch.yml                 DSH bundle：插入 Host 插件行
├─ lib/index.js                     Host 入口：解析 frontmatter，注册 bundled skill
├─ locale/{zh,en}.json              插件管理页标题/描述/详情路径
├─ docs/
│  ├─ DETAIL.md                     插件详情页文档
│  └─ RESEARCH-AND-PLAN.md          调研摘要、架构决策、开发规划与需求映射
├─ skills/douyin-game-studio/       ★ 可移植 Skill 的单一真源（导出 22 个文件）
│  ├─ SKILL.md                      入口：路由、8 条 P0 红线、8 阶段流程
│  ├─ README.md / LICENSE           独立 Skill 使用说明与 MIT 许可
│  ├─ references/                   8 份按需参考规程（研究/生命周期/测试/音频/授权/平台/坑/发布）
│  ├─ scripts/                      3 个确定性 Python 脚本
│  └─ assets/templates/             8 份工程模板
├─ scripts/export-skill.mjs         导出/校验 ../douyin-game-studio-skill
├─ test/
│  ├─ plugin.test.mjs               插件契约、manifest、资源路由与内容红线测试
│  └─ scripts.test.mjs              音频/授权/交付审计/导出相关脚本测试
├─ LICENSE                          MIT
├─ CHANGELOG.md                     版本变更
└─ README.md                        本文件
```

## 调研与设计依据

2026-12-31 通过 GitHub REST API 与仓库 README/SKILL 文档核查了以下上游（Star 数为当日快照）：

| 上游 | 许可证 | 借鉴的核心方法 | 明确不采用 |
| --- | --- | --- | --- |
| [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | Apache-2.0 | router 按需路由、Game Loop 预算、before→input→after 试玩、音频总线/响度/动态音乐、素材 provenance | 不搬运 82 个引擎专项；不套用其他引擎 API |
| [Whaocaii/ai-game-skills](https://github.com/Whaocaii/ai-game-skills) | MIT | 可观察结果、单一配置真值、可执行数值模型、QTE 全链路、固定/随机 seed 分离、反自动成功 | 不采用题材模板与全局魔法数值 |
| [Yuki001/game-dev-skills](https://github.com/Yuki001/game-dev-skills) | **无** | 仅借鉴公开的方法思路：平衡模型、证据等级、模型保真 vs 参数适配 | **不复制任何正文、模板、脚本或资源** |
| [FishCityBee/indie-game-development-skill](https://github.com/FishCityBee/indie-game-development-skill) | MIT | PM 门禁与交接、音频事件/状态表、S0–S3、证据与结论分离、无工具时只交任务 | 不照搬 12 个独立模块；不强迫单机小品做多人压测 |
| [skills-repo/indie-game-developer](https://github.com/skills-repo/indie-game-developer) | MIT | L1–L5 渐进披露、确定性资源脚本、分层 QA 与性能基线 | 不采用与抖音小站无关的 Steam/像素美术内容 |
| [owoevan-dev/music-skill](https://github.com/owoevan-dev/music-skill) | MIT（代码）；示例 CC0；音色库各自许可 | 写谱→检查→渲染→分析、循环五维、竖分层/横切换、目标响度与交付核对 | 不捆绑其音色库/示例，不自动下载；未安装时不虚构调用 |
| [music-composition-skills](https://github.com/jtydhr88/music-composition-skills)、[wish-motion/skills](https://github.com/wish-motion/skills)、[claude-ai-music-skills](https://github.com/bitwize-music-studio/claude-ai-music-skills) | MIT / MIT / CC0-1.0 | 一份音乐规格多处复用；CC0 真乐器登记；提示式歌曲生成也要记录结构与权利 | 不默认依赖外部生成模型/账号 |

完整来源 URL、Star/推送时间、许可证原文位置与更新清单见 [upstream-research.md](skills/douyin-game-studio/references/upstream-research.md)；架构决策与需求映射见 [RESEARCH-AND-PLAN.md](docs/RESEARCH-AND-PLAN.md)。

## 开发与验证

```powershell
# 仅语法检查
npm run check

# 自动化测试（Node 内置 test runner + Python 3；当前 12 项）
npm test

# 完整验证：语法检查 → 导出独立 Skill → 12 项测试 → 导出逐文件哈希校验
npm run verify
```

- 插件注册测试用 mock `ctx.skills.register` 校验 `source: bundled`、`resourceBase`、frontmatter 描述、`config.enabled=false` 与缺失服务降级；真实 DSH 中的安装/展示需在目标 profile 中启用后确认。
- 脚本测试覆盖：BGM 循环 WAV 与 sidecar、SFX 与 ffmpeg 缺失诚实报告、素材白名单/许可证缺失/哈希错误/缺 BGM/`.woff2` 反例、交付审计完整 fixture 与缺封面/坏 ZIP/授权失败/空目录反例。
- 本地静态检查还验证了 20 个 Markdown 文件内部链接、5 个 JSON 文件、图标 SVG 可在明暗背景下渲染、`npm pack --dry-run` 文件清单不含 `test/` 或 `__pycache__`。

## 已知限制

- **Host-only**：只注册 Skill，不提供 DSH Web UI 页面，也不替代官方 CLI 或 `douyin-interact-bridge-skill`。
- **不捆绑平台工具**：不打包抖音小站 CLI，不自动登录/上传/发布；平台格式与规则以官方当前版本为准。
- **音频质量**：自带合成器提供技术正确、可循环、可复现的原创起点，不保证主观听感；真实听感/真机兼容未测时必须标注 `not_measured`。
- **静态检查边界**：`check_assets.py` 与 `audit_delivery.py` 只检查清单、哈希、尺寸、链接与文件结构，不构成法律意见，也不证明玩法、画面或真实设备体验。
- **快照时效**：字体白名单、上游仓库信息与样例许可证于 2026-12-31 核对；发布前按参考文件的更新清单复核当前许可证与官方规则。

## 参与贡献

欢迎提交 issue 或 PR：

1. 先开 issue 说明使用场景/复现（安装问题请附 DSH 版本、Node/Python 版本与完整报错）。
2. 改动技能正文或脚本时，**只改 `skills/douyin-game-studio/` 内的单一真源**，不要单独编辑导出目录。
3. 涉及平台规则时，先核对当前官方 `douyin-interact-bridge-skill` 与 CLI；不要固化会过期的活动/日期/配额。
4. 涉及新上游时，记录 URL、许可证与快照日期，并遵守“无许可证只借鉴方法、不复制文本/代码”。
5. 提交前运行 `npm run verify` 与 `node scripts/export-skill.mjs --check`；新增行为请补测试。
6. 提交信息使用 `<type>: <short description>`（如 `docs: ...`、`feat: ...`、`fix: ...`）。

## 许可与致谢

- 本插件代码、Skill 文本与脚本采用 **MIT**，见 [LICENSE](LICENSE)。
- 调研中引用的上游仓库只用于方法分析与来源标注；未复制无许可证仓库的正文/代码，未随包分发第三方字体、音色库或示例音频。完整来源与许可证边界见 [upstream-research.md](skills/douyin-game-studio/references/upstream-research.md)。
- 感谢以下开源项目与社区的工作为本技能提供方法参考：[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)、[ai-game-skills](https://github.com/Whaocaii/ai-game-skills)、[game-dev-skills](https://github.com/Yuki001/game-dev-skills)、[indie-game-development-skill](https://github.com/FishCityBee/indie-game-development-skill)、[indie-game-developer](https://github.com/skills-repo/indie-game-developer)、[music-skill](https://github.com/owoevan-dev/music-skill)、[music-composition-skills](https://github.com/jtydhr88/music-composition-skills)、[wish-motion/skills](https://github.com/wish-motion/skills)、[claude-ai-music-skills](https://github.com/bitwize-music-studio/claude-ai-music-skills)。

---

<p align="center"><sub>把想法做成真的能玩的东西，然后把每一步说清楚。</sub></p>

[![powered by dsh](https://img.shields.io/badge/powered_by-dsh-4D6BFE?style=flat-square&logo=deepseek&logoColor=white)](https://github.com/deepseek-ai/deepseek-harness)
