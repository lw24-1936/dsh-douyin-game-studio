# douyin-game-studio（独立 Skill）

面向抖音小站互动内容（小游戏/H5）的全流程 Agent Skill：设计 → 可玩原型 → 内容与数值 → 原创/授权 BGM 与 SFX → 开源字体与素材合规 → 分层测试与官方 CLI 验收 → 封面与上架交付。

## 适用

- 从一句玩法想法新建抖音小站互动内容；
- 改造/修复已有 Canvas 2D 或 Three.js 作品；
- 补关卡、BGM、音效、封面、上架文案；
- 验收、排障、准备发布包（上传/投稿仍需用户明确授权）。

不适用于普通官网/后台或非交互视频剪辑。平台命令与当前限制以已安装的官方 `douyin-interact-bridge-skill` 和 CLI 为准。

## 快速开始

1. 作为 Agent Skill 安装：把本目录完整放到宿主的技能目录中（如 `.agents/skills/douyin-game-studio/`），保留 `references/`、`scripts/`、`assets/`；或在 DSH 中安装同包的 `dsh-douyin-game-studio` 插件。
2. 对 Agent 说：“用 douyin-game-studio 做一个……并交付可玩版本/封面/BGM”。入口 `SKILL.md` 会按阶段路由到需要的参考与模板。
3. 单独使用脚本（Python 3.10+；无需第三方包）：

```bash
# 列出预设
python scripts/generate_audio.py list
# 生成 8 小节循环 BGM（WAV + .loop.json）
python scripts/generate_audio.py bgm --preset playground --bars 8 --seed 7 \
  --out assets/audio/bgm_playground.wav
# 生成一个音效（WAV + .sfx.json）
python scripts/generate_audio.py sfx --preset success --out assets/audio/sfx_success.wav
# 校验素材与字体许可
python scripts/check_assets.py --manifest licensing/asset-license-manifest.json \
  --project-dir . --require-bgm --douyin-profile --json
# 审计交付目录（含封面/报告等）
python scripts/audit_delivery.py . --require-docs --require-cover --require-bgm --json
```

## 结构

```text
SKILL.md                         # 单一入口：路由、红线、8 阶段流程
references/
  upstream-research.md           # 2026-12-31 GitHub 游戏/音乐 Skill 调研与许可证分析
  game-lifecycle.md              # 设计、Game Loop、架构、内容、手感、变更控制
  testing-and-qa.md              # L0–L7 分层验收、官方无头自检、阻塞五栏
  audio-and-music.md             # 音频简报、music-skill 衔接、合成器、混音/循环/接入
  fonts-and-asset-licenses.md    # 开源字体白名单、许可证、素材 provenance、校验器
  douyin-xiaozhan.md             # 容器、官方 CLI、上传/投稿边界
  pitfalls.md                    # 真实项目踩坑（预览 package 下载、授权、包体等）
  release-and-cover.md           # 交付集、1080×1920 封面、文案、可选视频
scripts/
  generate_audio.py              # 原创 BGM/SFX 合成器（Python 标准库）
  check_assets.py                # 授权清单/SHA-256/BGM/字体格式检查
  audit_delivery.py              # 静态交付审计
assets/templates/                # 设计/技术/测试/音频/授权/封面/文案/状态模板
```

## 关键约束

- 字体只用 `OFL-1.1`、`Apache-2.0`、`MIT`、`CC0-1.0`、`BSD-3-Clause` 白名单字体并保存许可证原文；**不默认使用阿里巴巴普惠体 3.0**（免费商用自定义许可，不是开源许可，且声明限制修改/转换）。
- BGM/SFX 必须可追溯：优先原创或 CC0；CC-BY 需署名；禁止未授权采样/旋律；交付前必须接入真实事件与状态。
- 验收以真实输入 + 双 DPR 官方无头自检 + 查看过的图像证据为准；模拟器/自检通过不等于抖音真机通过。
- 默认不执行安装平台工具、下载大型音色库、上传或投稿；这些都需要用户明确指令。

## 许可

本 Skill 文本与脚本采用 MIT（见 `LICENSE`）。调研中引用的上游仓库只用于分析与方法借鉴；未复制无许可证仓库的正文/代码，也未随包分发任何第三方字体或音频样本。
