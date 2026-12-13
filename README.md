# Personal AI Workflow

我的个人 AI 软件工程工作流：从任务规划、隔离执行、确定性检查，到独立审阅、集成与发布。

这套工作流主要用于 Windows 本地开发。长任务由 [OrchRuntime](https://github.com/DicSeek/orch-runtime/tree/f1ebab7b1156a22ad4b111db5ead216a3db0a114) 保存进度和检查结果，断线后可凭任务 ID 取回收据。本仓库提供配套的任务模板、示例、发布手册和本地复盘工具。实际派单需另外配置运行时与执行器。

## 先用合成数据试跑

在仓库根目录用 Python 3.11 或更高版本运行以下命令。报告只用标准库，无需联网、模型账号或运行时。

```powershell
python tools/workflow_report.py --events examples/events.sample.jsonl --receipts examples/receipts.sample.jsonl --delivery-log examples/delivery-log.example.csv
```

示例中有 5 个终态任务，3 个需要人工处理或执行异常的任务中，只有 1 个有原因码 `second_review_unavailable`。交付表单独记录 2 个需求，其中 1 个获接受并发布。任务和需求的分母不同，不能用任务通过率推算交付率。见[统计口径](docs/metrics.md)。

## 工作流

```mermaid
flowchart TD
    U[人：目标与验收条件] --> P[规划：任务范围与简报]
    P --> O[OrchRuntime：队列、状态与隔离工作区]
    O --> W[执行器：实现或只读分析]
    W --> C[确定性检查：路径、测试与格式]
    C --> R[按风险审阅与拍板]
    R --> I[集成分支]
    I --> M[显式发布检查与主分支提升]
    O --> L[账本与复盘]
    L --> P
```

图中主分支提升描述受控发布流程。当前示例固定在 OrchRuntime `f1ebab7`；该版本没有专用 `promote` 命令，发布步骤见[手动发布运行手册](docs/manual-release.md)。

## 从这里开始

1. 阅读[架构与实现状态](docs/architecture.md)和[兼容基线](docs/compatibility.md)，了解能力边界与已验证的运行时版本。
2. 复制[任务简报模板](templates/task-brief.md)来规划任务；它是 Markdown，不是可直接提交的运行时输入。
3. 对照[可执行示例](docs/quickstart.md)，准备已注册的仓库和命名检查，再使用配套 JSON Brief 派单。
4. 依据收据决定合并或丢弃；发布时按[手动发布运行手册](docs/manual-release.md)执行。
5. 用[指标定义](docs/metrics.md)复盘。示例事件均为合成数据；原始台账和交付日志保留在本地。

## 组件分工

| 组件 | 在工作流中的职责 | 当前定位 |
| --- | --- | --- |
| 人与规划器 | 定义任务、约束和验收条件，处理歧义与发布决策 | 流程核心 |
| OrchRuntime | 调度、worktree、任务状态、重试、检查和集成控制 | 外部运行时 |
| Sol / Codex CLI | 执行有界写任务 | 外部执行器 |
| Hydrogen / GemLatch | 只读分析与异构二审 | 可选外部执行器；需要审阅时必须满足门禁 |
| 仓库检查命令 | 测试、格式、静态检查与路径约束 | 按项目配置 |
| TraceJIT / MergeTX | 统一门禁、公共 API 风险信号 | 可选集成设想，部分能力待接入 |

## 现状与后续

跨会话取回结果、隔离并行改动、留存验收证据，对耗时长且有明确检查命令的任务最有价值。对一次性小改动，准备简报、启动执行器和复核收据可能比直接修改更耗时。`key_only` 会根据路径和改动规模触发二审，可能漏掉很小的公共接口变更。涉及接口兼容性时建议显式设置 `second_review` 为 `always` 并人工集成。版本差异见[兼容基线](docs/compatibility.md)。

当前公开指标是 2026-12-11 的单人历史快照，不是当前运行版本的表现。`ready` 不等于已合并或已发布，也不能直接当作写任务一次闭环率；不同 effort 的结果不构成因果比较。指标口径和未记录的数据见[指标定义](docs/metrics.md)。

## 仓库内容

```text
docs/architecture.md                   架构、边界与实现状态
docs/compatibility.md                  固定运行时提交与契约边界
docs/quickstart.md                     可执行任务示例
docs/manual-release.md                 当前版本的人工集成与发布步骤
docs/metrics.md                        脱敏指标与统计口径
docs/decisions/                        阶段决策
templates/task-brief.md                人工任务简报模板
examples/task-brief.example.json       运行时 JSON Brief 示例
examples/orch.example.toml             与 Brief 匹配的本地配置模板
examples/events.sample.jsonl           合成终态事件
examples/receipts.sample.jsonl         合成紧凑回执
examples/delivery-log.example.csv      可选的人工交付指标模板
tools/workflow_report.py              本地工作流指标报告，不联网
schemas/terminal-event-v1.schema.json  终态事件兼容 schema
schemas/task-brief-v1.schema.json      任务简报 schema
tests/                                 契约、跨文件一致性、链接与报告测试
.github/workflows/validate-examples.yml 持续校验
SECURITY.md                           本地执行边界与公开信息约定
```

设计文档记录的是方案和经验，不是自动授权执行的指令。使用时应结合任务范围与本地权限配置；worktree 与进程管理不构成不受信代码的安全沙箱。公开内容范围见[安全说明](SECURITY.md)。
