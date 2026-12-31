# 抖音小站游戏工坊

**一个技能，把“做个抖音小站小游戏”变成从玩法到上架都可检查的流程。**

`dsh-douyin-game-studio` 是 DeepSeek Harness 的 Host-only 技能插件，注册可移植的 `douyin-game-studio` Skill。它以当前官方 `douyin-interact-bridge-skill` 与 CLI 为平台权威，把玩法设计、可玩实现、音频与字体合规、分层验收和上架交付收束成 8 个阶段、8 份参考规程、8 份模板和 3 个确定性脚本。

## 适合谁

- 想把一句玩法想法做成可玩、可验收、可交付作品的独立开发者或小团队。
- 需要改造、修复、补内容或补 BGM 的已有抖音小站互动内容（Canvas 2D / Three.js / H5）。
- 需要在发布前整理封面、上架文案、素材授权和验收证据的项目。
- 不适用于普通官网/后台、非交互视频剪辑，或绕过平台授权与审核。

## 能做

- **玩法与范围**：设计简报、核心循环、可观察验收标准、垂直切片；明确本轮不做什么。
- **实现与内容**：状态机、固定步长、关卡/数值/参考解、存档迁移、手感与反馈、性能预算。
- **测试与证据**：纯逻辑与布局测试 → 官方 `check`/`pack` → 双 DPR 官方无头自检（真实输入）→ 独立详情冷启动 → 图像/音频/授权审计 → 归档指纹复验。
- **背景音乐与音效**：BGM 状态图、SFX 事件表、循环接缝/竖分层/横切换、混音与手势解锁；内置原创合成器，可选衔接已安装的 `owoevan-dev/music-skill`。
- **字体与素材合规**：开源免费商用字体白名单、许可证原文与 SHA-256 记录、素材清单校验；默认拒绝 NC/ND、无许可证与自定义免费商用字体。
- **封面与交付**：1080×1920 竖版封面方法、3:4 裁切安全区、上架文案、README、验收总结与最终静态审计。

## 怎么工作

1. 读取 `SKILL.md`，按当前任务只加载需要的参考与模板，不一次读完全部资料。
2. **阶段 0–3**：先明确范围与玩法，再写技术说明与可玩切片，最后扩内容与打磨；以 Game Loop 3/8/16/32 轮预算推动小步改动与重放。
3. **阶段 4**：先写音频简报再制作；生成或选择 BGM/SFX 并登记字体与全部素材许可。
4. **阶段 5**：按 L0–L7 分层验证；官方无头自检失败或降级只记 `failed/not_covered`，同一错误修两次即停并按五栏格式上报。
5. **阶段 6–7**：整理封面、文案、交付包与审计；上传/投稿只在用户明确授权并按官方流程执行。

## 内置脚本

三个脚本只依赖 Python 标准库，不联网、不自动上传。

```bash
# 原创 BGM / SFX（无外部采样；WAV + .loop.json / .sfx.json）
python skills/douyin-game-studio/scripts/generate_audio.py list
python skills/douyin-game-studio/scripts/generate_audio.py bgm --preset playground --bars 8 --out assets/audio/bgm_playground.wav
python skills/douyin-game-studio/scripts/generate_audio.py sfx --preset success --out assets/audio/sfx_success.wav

# 字体/素材许可、许可证文件与哈希检查
python skills/douyin-game-studio/scripts/check_assets.py --manifest licensing/asset-license-manifest.json --project-dir . --require-bgm --douyin-profile --json

# 发布包静态审计（文档 / 封面 / ZIP / 素材清单）
python skills/douyin-game-studio/scripts/audit_delivery.py . --require-docs --require-cover --require-bgm --zip release/<game>-douyin.zip --json
```

- **BGM 预设**：`playground`（116 BPM，明亮轻快）、`puzzle`（84 BPM，舒缓留白）、`festival`（126 BPM，饱满推进）；默认 8 小节，输出 44.1 kHz / 16-bit / 立体声 WAV，尾音回绕保证循环接缝。`--mp3` 可选，缺少 ffmpeg 时保留 WAV 并如实写入 `warnings`。
- **SFX 预设**：`click`、`bounce`、`success`、`fail`、`balance`、`alarm`。
- **授权检查**：字体仅接受 `OFL-1.1`、`Apache-2.0`、`MIT`、`CC0-1.0`、`BSD-3-Clause`；其他资产可额外使用带署名的 CC-BY；检查许可证文件、SHA-256、BGM 是否存在、循环样本范围与 `.woff2` 字体。
- **交付审计**：检查 README、设计说明、测试报告、上架文案、游戏入口、封面尺寸/格式/大小、ZIP 完整性与路径安全，并联动素材检查。

## 字体与音频的硬边界

- **不默认使用阿里巴巴普惠体 3.0**：它允许免费商用，但属自定义许可而非开源许可，并限制修改/转换，字体子集化存在合规不确定性。默认使用 Noto Sans SC、ZCOOL KuaiLe、Smiley Sans、LXGW WenKai、Source Han Sans 等 OFL 字体。
- **音频必须可追溯**：优先原创或 CC0；CC-BY 必须署名；禁止来源不明、NC/ND 或未授权采样。生成结果只是原创、可循环的起点，最终听感需在目标设备试听，未测项目标 `not_measured`。
- **不捆绑第三方资源**：不随包分发字体、音色库或示例音乐；上游仓库只用于方法研究与来源标注。

## 安装与调用

在 DSH 的 **Plugins** 页选择本插件目录，或在会话中执行：

```text
plugin_manager { action: "install_bundle", target: "github:lw24-1936/dsh-douyin-game-studio" }
```

启用后对 Agent 说“用 douyin-game-studio 做……”即可；也可以把 `skills/douyin-game-studio/` 导出为独立 Skill 给其他 Agent Skill 宿主使用。完整安装方式、脚本参数、仓库结构与开发验证见 [README](../README.md)，平台要点见 [SKILL.md](../skills/douyin-game-studio/SKILL.md)，上游调研与设计依据见 [RESEARCH-AND-PLAN.md](RESEARCH-AND-PLAN.md)。

## 限制与边界

- 平台格式/校验/上传规则以当前官方 `douyin-interact-bridge-skill` 与 CLI 为准；本插件不捆绑 CLI，也不自动安装音色库或平台工具。
- `check_assets.py` 与 `audit_delivery.py` 是静态辅助检查，不提供法律意见，也不证明玩法、画面或真实设备体验；官方无头自检与模拟器也不能替代抖音真机。
- 同一构建的证据才有效：改任何源文件、配置或资源后，旧 ZIP、哈希、截图与报告都要重新对齐。
- 字体白名单、上游仓库数据与样例许可证于 2026-12-31 核对；发布前按参考清单复核当前许可与官方规则。
- 本插件为 Host-only；不会自动修改 profile，也不会在用户未要求时上传或发布任何作品。
