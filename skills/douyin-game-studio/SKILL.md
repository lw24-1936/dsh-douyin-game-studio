---
name: douyin-game-studio
description: 抖音小站互动内容（小游戏/H5）全流程技能：玩法设计与可玩原型、Canvas 2D/Three.js 实现、关卡与数值、背景音乐与音效、开源字体与素材授权、分层测试与官方 CLI 校验/打包、竖版封面与上架交付。用于新建、改造、修复、验收、补 BGM 或准备发布抖音小站互动内容。硬规则：平台命令以已安装的官方 douyin-interact-bridge-skill 和 CLI 为准；验收必须有真实输入、双 DPR 无头自检和查看过的图像证据；字体只接受 OFL/Apache/MIT/CC0 等开源免费商用授权并保留许可证；BGM 优先原创/CC0 或明确商用授权；未获明确指令不得运行 upload 或 publish。
metadata:
  version: 1.0.0
  language: zh-CN
  research_snapshot: 2026-12-31
  license: MIT
---

# 抖音小站游戏工坊（douyin-game-studio）

把一句玩法想法或一个存量浏览器项目，做成**真的能玩、能被证据验收、音画与授权清楚、可打包交付**的抖音小站互动内容。

面向用户沟通时遵循官方口径：平台称“**抖音小站**”，最终产物称“**互动内容**”；用户说“小游戏”时按互动内容理解。保留命令名、SDK 名、`game.json`、`openplay.json` 等技术标识原样。

## 权威来源与适用范围

1. **平台格式、校验、打包、上传、投稿**：以当前已安装的官方 `douyin-interact-bridge-skill`、当前 CLI 的 `--help-json` 和输出为准；本技能不复制可能过期的平台规则。两者冲突时官方优先。
2. **宿主已有工作流**：项目 `AGENTS.md`、Game-Anything `ga start/next` 或其他已启用流程优先。先恢复现有流程，再把本技能用于游戏设计、实现、测试、音频、字体授权和交付。
3. **本技能的职责**：补全“设计 → 可玩切片 → 内容与音频 → 测试 → 上架资产”的完整产品流程、证据门禁和开源合规；不替代官方 CLI，不自动安装平台工具、音色库或第三方 Skill。
4. **适用**：新建/改造抖音小站互动内容、修 Bug、加关卡/BGM/封面、做验收与发布准备。非交互视频剪辑、纯官网/后台不适用。

## 路由表（按需读取，不要一次全读）

下列路径相对本技能目录；`scripts/` 用 `python`/`python3` 调用。

| 当前任务 | 先读 | 模板与脚本 |
| --- | --- | --- |
| 新游戏、大改、排期、Game Loop 迭代 | `references/game-lifecycle.md` | `assets/templates/design-brief.md`、`assets/templates/project-status.json` |
| 写代码、状态/存档/关卡架构、性能与手感 | `references/game-lifecycle.md` | `assets/templates/technical-spec.md` |
| QA、试玩、数值验证、失败排查、阻断上报 | `references/testing-and-qa.md`、`references/pitfalls.md` | `assets/templates/test-plan.md`、`scripts/audit_delivery.py` |
| 背景音乐、音效、混音、循环与状态切换 | `references/audio-and-music.md` | `assets/templates/audio-brief.md`、`scripts/generate_audio.py` |
| 选字体、素材来源、许可证、版权记录 | `references/fonts-and-asset-licenses.md` | `assets/templates/asset-license-manifest.json`、`scripts/check_assets.py` |
| 封面、上架文案、README、视频/发布包 | `references/release-and-cover.md` | `assets/templates/cover-brief.md`、`assets/templates/release-copy.md` |
| 抖音小站容器/打包/上传/投稿规则 | `references/douyin-xiaozhan.md` + 官方 `douyin-interact-bridge-skill` | 官方模板与 CLI |
| 复盘来源、更新本技能、许可证边界 | `references/upstream-research.md` | 在插件根目录运行 `npm run verify` 与导出脚本 |

遇到只修改一个数值或一个按钮的小任务，只读受影响路径，不强迫重走全套流程；但凡涉及平台包、字体、音频或最终交付，仍执行下列红线。

## 非协商红线（P0）

1. **可玩闭环优先**：交付真实可操作循环（开始 → 操作 → 反馈 → 成功/失败 → 重来）；静态图、假按钮或预录动画不算游戏。
2. **证据必须绑定版本**：测试结论必须指出构建指纹、环境、操作、预期/实际结果与证据路径。截图只证明画面，不证明操作；纯逻辑测试通过不证明浏览器或真机通过；模拟器通过要注明“实际效果以抖音真机为准”。
3. **官方无头自检是验收主路径**：按 `references/testing-and-qa.md` 执行真实输入（真实触摸链路）、`--dpr both`、`--actions`、`--evidence` 和独立详情冷启动。不要用普通可见预览代替验收，也不要手写假 `window.dy`/假状态绕过入口。CLI 普通预览出现 `package` 下载提示时不要当作游戏资源，不要随意下载或修改浏览器安全设置；改用官方无头自检并记录阻塞（见 `references/pitfalls.md`）。
4. **字体只用开源免费商用授权**：默认仅接受 `OFL-1.1`、`Apache-2.0`、`MIT`、`CC0-1.0`、`BSD-3-Clause`。必须保留上游许可证、来源 URL、版本与 SHA-256，并写入素材清单；不接受“免费下载”“个人免费”“无许可证”或 NC/ND 授权。**阿里巴巴普惠体 3.0 允许免费商用，但不是开源许可证且声明限制修改/转换，子集化有额外合规风险，不作为本技能默认字体**（见 `references/fonts-and-asset-licenses.md`）。
5. **BGM 与音效可追溯**：优先原创或 CC0；使用 CC-BY 必须保留署名；不得截取现有游戏/影视/歌曲旋律或未授权音频。所有音频写入素材清单；抖音包内只播放预渲染文件，不在运行时合成。
6. **上传与投稿分开授权**：只有用户明确要求才运行 `upload` 或 `publish`；上传后仍是未投稿草稿，`publish` 还要求用户确认最终标题、封面与版本。绝不索取密码、验证码、Cookie 或令牌；登录只走官方浏览器授权流程。
7. **最终包不可静默改**：已验证的 ZIP 有 SHA-256；任何代码、关卡、资源、字体或封面变更都可能使旧证据失效。发布前重跑受影响门禁并更新指纹，不在旧包上“口头覆盖”。
8. **不制造通过**：任一 P0/S0/S1 缺陷、工具链不可用、真实触摸未覆盖或必要证据缺失，只能记为 `failed` / `not_covered`。同一报错修两次仍在，停止盲试，按 `references/testing-and-qa.md` 的五栏格式报告。

## 标准流程（8 个阶段）

| 阶段 | 目标 | 最小产出 | 通过门禁 |
| --- | --- | --- | --- |
| 0 接管与定界 | 确认真实项目、引擎/版本、平台范围、旧改动与本次权限 | `project-status.json`、现状摘要 | 知道要保留什么、不做什么；未破坏旧版本 |
| 1 玩法与范围 | 把想法变成一句话可玩目标 | `design-brief.md`（核心循环、操作、胜负、局时、难度、范围、假设） | 用户看得懂玩法；Feed 首屏 1–3 次点按能试玩；无不可验证的大词 |
| 2 技术设计与切片 | 先打通最短可玩闭环 | `technical-spec.md`、可运行原型、纯逻辑测试入口 | 真实操作-反馈-结果成立；关键假设有证据 |
| 3 内容与打磨 | 扩关卡、补教学、数值、表现与手感 | 关卡表/参考解、状态与存档、至少一轮真实试玩记录 | 核心路径、失败路径、重开与相邻状态回归通过 |
| 4 音频与素材合规 | 做 BGM/SFX、定字体、补齐授权 | `audio-brief.md`、`asset-license-manifest.json`、字体/音频文件及许可证 | `check_assets.py --require-bgm` 0 错；没有无授权素材 |
| 5 分层验证 | 证明功能、布局、音画、性能、包体 | `test-plan.md` 的实际结果、证据目录、无头自检报告 | 引擎/布局测试、官方 `check`、双 DPR 自检、冷启动、查看过截图；`report.errors=0` |
| 6 上架与交付 | 把作品变成可发送的发布包 | README、验收报告、最终总结、`cover-mobile-9x16.png`、release ZIP、文案 | `audit_delivery.py` 0 错；封面亲自查看；ZIP 指纹已记录；`pack` 成功 |
| 7 交接与发布 | 按用户选择完成上传/真机/投稿，或停在本地交付 | 预览方式、真实限制、下一步 | 交付话术据实；`upload`/`publish` 都有明确授权与用户确认 |

### 阶段要点

- **Stage 0–1**：先看项目再决定是否新建；保留现有技术与风格。默认优先 Canvas 2D + 一个小到可验证的垂直切片；不要动辄上完整引擎、后端或 50 关。用 `references/game-lifecycle.md` 的 Game Loop 预算控制轮次（默认最多 8 轮，每轮必须有“改动 → 重放 → 保留/回退”记录）。
- **Stage 2–3**：把**规则/数值**与**渲染/输入**分开。单一数值来源，关卡数据驱动；用固定步长和可复现随机种子；提供无 DOM 的引擎入口用于批量测试。UI 适配安全区、横竖屏、触摸/鼠标/键盘；所有可点区域在 Feed/详情各自满足官方最小尺寸。实现后每版先跑最小测试，再进入下一项。
- **Stage 4**：先列出音频事件与音乐状态，再生成/选择音频；不要事后塞一首不合适的循环曲。默认原创合成器回退见 `scripts/generate_audio.py`；若已安装 `owoevan-dev/music-skill`，按 `references/audio-and-music.md` 的衔接方式使用其“写谱 → 检查 → 渲染 → 分析”链路。字体从 `references/fonts-and-asset-licenses.md` 的已核验白名单选，下载官方许可证快照并登记。
- **Stage 5**：分层验证，不把“某项通过”当全绿：L0 静态/语法 → L1 纯逻辑单元 → L2 布局与关卡数据 → L3 官方 `check` → L4 真实输入无头自检（DPR1+DPR2、操作用例、Feed↔详情往返）→ L5 独立详情冷启动 → L6 图像/音频/性能/包体/授权 → L7 归档与最终 ZIP 指纹复验。命令、证据和硬停条件见 `references/testing-and-qa.md`。
- **Stage 6**：封面默认只做一张 **1080×1920 竖版 PNG**，主体放中间以兼容 3:4 裁切；用游戏实际美术/渲染或明确授权的原创图，标题层级清楚，亲自查看大图与 270×480 缩略图，不把固定关卡容差或未实现功能写上海报。输出到 `release/listing/`，不要放进游戏工程包。
- **Stage 7**：用户只要求制作时，停在本地交付与官方预览入口；用户明确要求发布时，再按 `references/douyin-xiaozhan.md` 的官方流程处理登录、标题、封面、上传和投稿。每个互动内容只投稿一次，投稿后不能更新。

## 结果汇报格式

交付时先说用户能得到什么（文件/链接/怎么玩），再列已验证证据与范围边界：

1. 产物路径与构建指纹（ZIP 大小/SHA-256；或源码入口）。
2. 核心改了什么、玩法/音画亮点一句话。
3. 实际执行的测试与结果（数字必须来自报告）；列出未覆盖/未验证项（如真机、真实听觉、DPR 等）。
4. 素材与字体授权结论（清单路径、许可证、BGM 来源）。
5. 如需下一步：只给当前用户动作（例如“确认标题与封面后我再打开上传/发布页”），不替用户做外部发布决定。

## 完整开发与测试门禁

以下任一缺失时不得宣称“完整交付”：
- 设计简报、技术说明、测试计划与实际结果、README、上架文案、验收总结；
- 可运行构建 + 自动化逻辑/布局测试 + 官方 `check`/`pack` + 双 DPR 无头自检与独立详情冷启动；
- 亲自查看过 Feed/详情/关键状态截图与封面，并记录 `report.errors`/控制台/网络失败；
- 字体与音频的授权清单通过 `scripts/check_assets.py --require-bgm`，且 `scripts/audit_delivery.py` 通过；
- 最终 ZIP 未混入 cover、测试证据、未授权素材或旧版本；ZIP SHA-256 与记录一致。

来源与借鉴说明：`references/upstream-research.md` 记录 2026-12-31 对 GitHub 上游游戏/音乐 Skill 的调研、许可证和采用边界。
