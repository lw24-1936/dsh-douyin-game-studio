# 测试计划与结果：<作品名 / 构建指纹>

- 源版本/git commit：
- 官方 ZIP 路径 / 大小 / SHA-256：
- 配置/关卡版本：
- 环境：OS / Node / Python / 浏览器 / CLI 版本 / DPR / 视口 / 是否真实触摸
- 本轮要回答的问题：
- 本轮明确不覆盖：

## 1. 分层策略

| 层级 | 是否适用 | 命令/位置 | 构建/证据 |
| --- | --- | --- | --- |
| L0 静态/官方 check |  |  |  |
| L1 纯逻辑引擎 |  |  |  |
| L2 布局/关卡数据 |  |  |  |
| L3 官方 pack/包体 |  |  |  |
| L4 无头真实输入（DPR1+2） |  |  |  |
| L5 独立详情冷启动 |  |  |  |
| L6 图像/音频/性能/授权 |  |  |  |
| L7 归档/ZIP 指纹复验 |  |  |  |

## 2. 用例与结果

| ID | 层级 | 前提 | 操作（真实输入） | 预期 | 实际 | 证据路径 | 状态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T-01 | L1 |  |  |  |  |  | 待执行 |
| T-02 | L2 |  |  |  |  |  | 待执行 |
| T-03 | L4 |  |  |  |  |  | 待执行 |
| T-04 | L5 |  |  |  |  |  | 待执行 |

状态只使用：`pass` / `fail` / `not_covered` / `not_applicable`。`pass` 必须附实际证据，不把“计划执行”写成通过。

## 3. 官方报告摘要

- `check-final.json`：exit code / ok / errors / warnings / package 统计
- `pack-final.json`：exit code / zip / sha256 / bytes
- 无头自检（Feed 往返）：exit code / ok / selftest status / report.errors / 步骤通过数 / 降级项
- 无头自检（独立详情冷启动）：exit code / ok / selftest status / report.errors
- 首屏首帧/就绪、运行时错误/网络失败：

## 4. 图像与音频人工检查

- 已查看截图（路径/场景/日期）：Feed 首屏、详情主要状态、成功/失败/重开、宽/窄视口
- 看到的问题/已修问题：
- BGM/SFX 试听/检测：循环接缝、静音、并发、切页恢复、响度峰值；无法听测的 `not_covered`
- 封面已查看大图/缩略图：是/否；问题与结论

## 5. 缺陷与返修记录

| ID | 严重性 S0–S3 | 复现步骤 | 影响 | 修复/回退 | 重跑证据 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

## 6. 阻塞/未覆盖与最终结论

- 阻塞点（五栏格式见 testing-and-qa.md；无则写无）：
- 未覆盖项与原因：
- 最终结论：`not_ready` / `ready_for_local_delivery` / `ready_for_upload` / `published`（按实际，不夸大）
- 本轮使用 Game Loop 轮次（若有）：___ / ___
