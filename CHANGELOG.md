# Changelog

## 1.0.0 — 2026-12-31

首次发布 `dsh-douyin-game-studio` Host 插件与 `douyin-game-studio` 可移植 Skill。

### 新增
- 单一入口 `SKILL.md`：8 阶段开发/验收流程、按需路由、P0 红线与最终交付清单。
- 8 份参考规程：GitHub 上游调研、游戏生命周期、分层测试与 QA、BGM/音效/混音、开源字体与素材授权、抖音小站容器与发布、真实项目坑、封面与交付物。
- 8 份模板：设计简报、技术说明、测试计划、音频简报、素材授权清单、封面简报、上架文案、项目状态 JSON。
- 3 个确定性脚本：
  - `scripts/generate_audio.py`：零第三方依赖的原创 BGM 循环与 SFX 合成器（44.1 kHz/16-bit/stereo WAV，可选用 ffmpeg 转 MP3）。
  - `scripts/check_assets.py`：字体/素材 SPDX 白名单、许可证文件、SHA-256、BGM 与 `.woff2` 等检查。
  - `scripts/audit_delivery.py`：README/设计/测试/文案/封面/ZIP/素材清单的静态交付审计。
- DSH Host 入口 `lib/index.js`：通过 `skills.register` 注册 bundled skill，支持 `config.enabled=false` 与清理。
- 展示资源：中英 locales、原创 SVG 图标（手柄 + 星芒）、插件详情文档、README 与 MIT LICENSE。
- `scripts/export-skill.mjs`：把插件内单一真源技能导出到 `../douyin-game-studio-skill/` 并校验逐文件哈希。
- 自动化测试：插件注册、资源引用、模板与脚本、音频波形、授权检查、交付审计、导出同步。
- 文档：参考开源项目常见写法重写 README（图标横幅、徽章、目录、快速开始、Mermaid 流程图、8 阶段门禁表、L0–L7 测试表、脚本示例、合规说明、已知限制与贡献指引），同步润色插件详情页与仓库元数据（repository / bugs / homepage / author）。

### 调研基线
- 2026-12-31 核查 6 个指定仓库与 3 个补充音乐仓库的许可证/定位；不复制无许可证仓库内容；不捆绑上游音色库或示例音频。
- 字体白名单基于 OFL-1.1 官方许可证原文；明确记录阿里巴巴普惠体 3.0 自定义免费商用许可不纳入默认开源字体白名单。
