# GitHub 游戏与音乐 Skill 调研（2026-12-31）

本文件记录 `douyin-game-studio` 的调研快照：查了什么、各仓库的许可证、借用了什么、明确没有采用什么。Star/推送时间会变化，更新技能时按文末清单重新核对；本技能不复制上游正文或素材。

## 1. 样本与许可证

元数据来自 GitHub REST API，正文来自各仓库默认分支的 README / SKILL / 特定 reference（2026-12-31 抓取）。表内 Star 为当日快照。

| 仓库 | Star | 许可证 | 定位与规模 | 本技能采用 | 明确不采用 |
| --- | ---: | --- | --- | --- | --- |
| [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | 19,722 | Apache-2.0 | 82 个专项 Skill + router，覆盖 12 种引擎；3.0 引入 Game Loop | 路由优先；Game Loop 预算 3/8/16/32 轮；真实输入 before→input→after；音频总线/响度/动态音乐；素材 provenance 字段 | 不复制 82 个引擎专项、不套用 Godot/Unity API、不自动安装上游包 |
| [Whaocaii/ai-game-skills](https://github.com/Whaocaii/ai-game-skills) | 10 | MIT | 24 个 Skill（v0.2.1）：数值、QTE H5、自由输入、打击感、背包等 | 任务写成玩家可观察结果；按问题加载最小模块；QTE 的 `full_run/author/implement/verify`、冻结规格与构建哈希、反自动成功、固定 QA seed 与正式随机分离 | 不提供全局魔法数值；不照搬 QTE 题材模板；不引入其 Python 安装器 |
| [Yuki001/game-dev-skills](https://github.com/Yuki001/game-dev-skills) | 165 | **无** | 27 个 SKILL.md（含 GAT/GAT-Lite 多份布局）：架构、平衡分析、设计评审、图像规则等 | 只借鉴公开暴露的方法：平衡分析必须执行模型/参数扫描、区分模型保真度与参数适配、证据等级 | **没有许可证，不复制任何正文、模板、脚本或资源**；只把通用方法用自己的话重写并记录来源 |
| [FishCityBee/indie-game-development-skill](https://github.com/FishCityBee/indie-game-development-skill) | 3 | MIT | 12 个模块，`indie-game-pm` 为入口；覆盖策划、数值、工程、美术、音频、QA、发布 | PM 阶段门禁与交接；`game-audio` 的事件表、循环/切换/变体/并发/许可；QA 分层、S0–S3、证据与结论分离；无工具时只交制作任务不虚构音频 | 不安装其整套 12 模块；不重复它的通用 PM 模板；不要求单机小品执行多人压测 |
| [skills-repo/indie-game-developer](https://github.com/skills-repo/indie-game-developer) | 3 | MIT | “superpower” L1 路由 / L2 reference / L3 子技能 / L4 脚本 / L5 模板；6 个子技能（Three.js、视觉、像素、Steam） | 渐进披露；确定性脚本守资源/结构；引擎无关资源清单；QA 与性能分层；外部模板不冒充引擎文档 | 不采用其像素美术提示词和 Steam 运营内容（与抖音小站无关）；不照抄 L1–L5 目录层级 |
| [owoevan-dev/music-skill](https://github.com/owoevan-dev/music-skill) | 544 | MIT（代码）；示例/录音 CC0，音色库各自有许可 | 一个 `music-production` Skill：写谱 → 检查 → 演奏 → 渲染 → 混音 → 测量；32 套采样音色库、MIDI/WAV/FLAC/分轨；只做器乐 | 游戏循环五个接缝维度（节拍/音高/音色/音量/突兀度）；竖分层与按小节横切；intro/loop/outro、stinger；目标 LUFS 与真实峰值；循环格式与交付；先定玩法用途再写曲 | 不打包其约 4 GB（装齐约 10–15 GB）音色库；不自动下载工具；不把源乐谱/示例当游戏 BGM；其 skill 未安装时只按本文方法或本地合成器工作 |
| [jtydhr88/music-composition-skills](https://github.com/jtydhr88/music-composition-skills) | 295 | MIT | 29 个音乐编配/风格 Skill；ARR-SPEC 作为唯一规格 | “一份音乐规格，四处复用”：交接、A/B、编译、验收基线；写清 tempo/key/form/instrument/energy 再生成或编配 | 不引入 Suno/YuE 等外部模型；不强行展开 29 个风格模块 |
| [wish-motion/skills](https://github.com/wish-motion/skills) | 288 | MIT | 3 个 Skill：宣传片、音乐视频、CC0 真乐器（40+ 件乐器） | 外部乐器/采样必须逐个登记许可与来源；CC0 真乐器优先于来源不明素材 | 不使用其视频/Blender 流程；不默认下载其音色包 |
| [bitwize-music-studio/claude-ai-music-skills](https://github.com/bitwize-music-studio/claude-ai-music-skills) | 818 | CC0-1.0 | 面向 Suno 的人机音乐制作工作流（辅助观察，非本技能默认链路） | 仅提醒：提示式歌曲生成也要保留风格 brief、歌词/结构、权利与来源记录 | 不把依赖 Suno 生成或账号的结果当作本地可交付 BGM；不自动调用外部模型 |

补充说明：
- `adobe-fonts/source-han-sans` 的仓库 API 许可证字段是 `NOASSERTION`，但上游 `LICENSE.txt` 正文是 OFL-1.1（保留字体名 “Source”）；判断字体许可要看随字体分发的许可证原文，并在项目内保存快照。
- 许可证差异是硬差异：`awesome-gamedev` 为 Apache-2.0；Whaocaii、FishCityBee、skills-repo、music-skill、music-composition-skills、wish-motion 为 MIT；Yuki001 为无许可证。若未来要复制任何上游文字/脚本，先保留原 `LICENSE`/`NOTICE` 并做逐文件标注；本技能当前不这样做。

## 2. 提炼出的共性方法

### 2.1 单一入口 + 按需路由

`awesome-gamedev-agent-skills` 的 router 先认项目和任务，只加载当前一步需要的 Skill；`skills-repo/indie-game-developer` 用 L1→L2→L3→L4→L5 渐进披露；`indie-game-pm` 只按风险调度受影响专业；Whaocaii 明确“不按游戏类型一次加载所有模块”。本项目因此采用：一个 `SKILL.md` 入口 + 按阶段读取 6 个 reference + 模板 + 确定性脚本，不把 100 页规则塞进入口。

### 2.2 先有可玩闭环，再有规模和润色

`game-loop` 把“一轮”定义成：改一项 → 重放 → 看结果 → 保留或回退；默认 Arcade 最多 8 轮，Quick Play 3 / Overdrive 16 / Insane 32，用户限制优先。`FishCityBee` 强调不以文档完成当游戏完成。本项目把它和“最小可玩切片”结合：先让开始→操作→反馈→结束→重开成立，再扩展关卡和美术；每轮必须绑具体路由或反例，不盲目叠加内容。

### 2.3 规则、数值、显示、测试共享同一真值

Whaocaii 的数值编排要求同一参数只有一个来源、可观察结果、单位/范围/依赖明确；Yuki001 的平衡分析要求执行模型和边界案例，区分数学、模拟、试玩证据；FishCityBee 反对硬编码数字覆盖策划参数、反对伪造成功。本项目落到 `game-lifecycle.md`：纯逻辑引擎 + 关卡数据 + 单一配置；固定步长与显式随机流；批量测试直接导入引擎；说明影响体验的是哪个参数而不是“再加一点伤害”。

### 2.4 验收是分层的，不是一句“能跑”

`web-game-playtest` 要求有明确 before→input→after、失败/重开、真实输入、读控制台/网络/截图、开多个视口，并明确“截图不是玩法证明”；Whaocaii 的 QTE 验收进一步要求静态检查、构建哈希、真实浏览器输入、反自动成功、固定与随机 seed、归档复测；FishCityBee 用 S0–S3 和测试用例证据。本项目据此建立 L0–L7 分层门禁，并把抖音官方双 DPR 无头自检作为 L4 主路径，独立详情冷启动作为 L5；归档与最终 ZIP 指纹作为 L7。

### 2.5 音频从“事件与状态”开始，不从音频文件开始

`audio-design` 先列播放器/总线/事件，再设总线和响度；`game-audio` 把声音绑定事件（谁听、循环、优先级、并发、缓冷、淡入淡出、暂停/读档）；`music-skill` 的游戏音乐文档强调循环接缝的五个维度、重复听感、竖分层、按小节切换、stinger/outro 和格式差异。本项目把这些吸收为 `audio-and-music.md` 的音频简报、BGM 状态图、循环/响度/接入/测试流程，并提供不依赖外部模型的原创合成器回退脚本。

### 2.6 素材与字体从“下载”升级为“许可证可追溯”

`create-game-assets/references/provenance.md` 要求每个资产记来源、日期、模型/工具、许可及版本、署名、修改/再分发限制、修改人；FishCityBee 提醒 AI 生成不自动等于无版权风险。字体方面，调研发现 **阿里巴巴普惠体 3.0 是免费商用自定义许可，不是开源许可证**，法律声明还限制修改/转换（因此子集化不能当无风险默认动作）；本项目默认白名单改用 OFL 等明确开源许可字体，详见 `fonts-and-asset-licenses.md`。

### 2.7 交付必须短而诚实

Gamedev 的 game-loop 要求先给文件/链接/怎么运行，再给已测与未测；FishCityBee 要求说明 NOT_RUN；官方技能要求不把模拟器当抖音真机。本项目最终回复必须列出产物、构建指纹、实测范围、未验证项与授权结论；封面、README、短视频等宣传资产必须与该版本实际能力一致。

## 3. 明确没有采用的模式

- **不把 82 个引擎 Skill、29 个乐理 Skill 或 12 个独立角色全部安装/合并**：会淹没上下文，且大部分不适用 HTML5/抖音小站。上游已安装时按宿主路由单独使用；本项目不调用、不自动安装。
- **不止步于设计文档或音乐 prompt**：没有可运行构建、没有实际输入验证、没有 BGM/SFX 文件接入，都不算完成。
- **不依赖外部 AI 音乐/歌曲生成账号来交默认 BGM**：外部生成结果的权利与可用性需单独确认；默认路径是可复现的原创合成器或已安装的本地音乐系统。
- **不信任“免费”/“无版权”/“AI 生成”这些字眼本身作为许可证**：一律查原始来源、保存许可证文本、登记 SPDX 标识与必要署名。
- **不因为单次测试通过就跳过图片查看、独立冷启动或冷启动审计**：工具种类不同，证明的命题不同。

## 4. 具体采用的来源锚点

| 本技能文件 | 主要来源锚点 |
| --- | --- |
| `references/game-lifecycle.md` | awesome-gamedev `game-loop`、`router`、`game-ui-ux`、`level-design`、`game-docs`；FishCityBee `indie-game-pm`、`game-engineering`、`game-level-content`；Whaocaii `number-orchestrator`；Yuki001 `game-balance-analysis`（方法借鉴） |
| `references/testing-and-qa.md` | awesome-gamedev `web-game-playtest`；FishCityBee `game-qa-playtest`、`playtest.md`；Whaocaii `build-instant-qte-h5`；官方 `douyin-interact-bridge-skill`；本项目《怪兽跷跷板》实测经验 |
| `references/audio-and-music.md` | awesome-gamedev `audio-design` + `adaptive-music.md`；FishCityBee `game-audio` + `audio-workflow.md`；music-skill `game-music.md`、`style-map-game.md`、`README.zh-CN.md`；music-composition-skills README（ARR-SPEC）；wish-motion `instruments-catalog.md` |
| `references/fonts-and-asset-licenses.md` | awesome-gamedev `provenance.md`；Google Fonts `OFL.txt`；Smiley Sans / LXGW WenKai 上游许可证；阿里巴巴普惠体 3.0 法律声明（边界说明） |
| `references/douyin-xiaozhan.md`、`references/pitfalls.md` | 已安装官方 `douyin-interact-bridge-skill`；本项目《怪兽跷跷板》交付/预览排障记录（2026-12-31，CLI 1.3.3 Windows） |
| `references/release-and-cover.md` | FishCityBee `game-release-operations`；skills-repo 的资源引用校验思路；本项目《怪兽跷跷板》封面实操复盘 |
| `scripts/generate_audio.py`、`scripts/check_assets.py`、`scripts/audit_delivery.py` | 本项目原创实现；不复制任何上游脚本 |

## 5. 更新本技能时怎么复核

1. 重新读取八个核心仓库的 README、LICENSE 与选定 `SKILL.md`，先看许可证是否变化；无许可证的仓库仍不复制文本/代码。
2. 音乐 Skill 若已安装：按 `owoevan-dev/music-skill` 的当前 `SKILL.md`、`references/game-music.md` 与 `schema-clock-and-loop.md` 核对循环和交付字段，不沿用本文的旧版本号。
3. 检查字体白名单的来源（Google Fonts / 官方 GitHub）和许可证原文；不要因为“免费商用”宣传把非开源许可加入名单。
4. 抖音小站命令、包体、容器、封面、上传规则只以当前官方 CLI 与其 Skill 为准；本技能不固化活动/日期/政策。
5. 修改后运行 `python scripts/check_assets.py` 自测、`npm test`、`npm run verify`，并重新导出 `douyin-game-studio-skill`。
