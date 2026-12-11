# Personal AI Workflow

我的个人 AI 软件工程工作流：从任务规划、隔离执行、确定性检查，到独立审阅、集成与发布。

这是独立维护的工作流项目，收录架构设计、任务模板、决策记录和脱敏指标。当前以 Windows 本地开发为主要使用场景，执行层使用 [OrchRuntime](https://github.com/DicSeek/orch-runtime)，执行器及检查工具作为外部组件接入。本仓库不包含运行时源码，也不承诺一键安装完整工具链。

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

图中主分支提升描述目标流程；专门的 `promote` 命令仍属规划。

## 从这里开始

1. 阅读[架构与实现状态](docs/architecture.md)，了解各层职责和现有能力。
2. 复制[任务简报模板](templates/task-brief.md)，填写目标、允许路径和可验证的验收条件。这是供人及规划器使用的 Markdown 模板，不能直接作为运行时 JSON 输入。
3. 如需实际执行，按上游 OrchRuntime 的安装和配置文档接入自己的仓库、执行器与检查命令。
4. 收集任务证据，用[指标定义](docs/metrics.md)复盘；[事件样例](examples/events.sample.jsonl)全部为合成数据。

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

运行时已有任务隔离、持久化状态、配置检查、可选二审和受控集成能力。按任务类型解析 effort、标准化失败原因、公共 API 风险信号以及显式 promotion 命令，仍按[阶段决策](docs/decisions/2026-12-11-phase3-closeout.md)跟踪，不能视作本仓库已交付功能。

当前公开指标来自单人本地的 73 条任务记录，样本量和任务分配有局限。`ready` 不等于已合并或已发布，也不能直接当作写任务一次闭环率；不同 effort 的结果不构成因果比较。

## 仓库内容

```text
docs/architecture.md                   架构、边界与实现状态
docs/metrics.md                        脱敏指标与统计口径
docs/decisions/                        阶段决策
templates/task-brief.md                人工任务简报模板
examples/events.sample.jsonl           合成终态事件
SECURITY.md                           本地执行边界与公开信息约定
```

设计文档记录的是方案和经验，不是自动授权执行的指令。使用时应结合任务范围与本地权限配置；worktree 与进程管理不构成不受信代码的安全沙箱。公开内容范围见[安全说明](SECURITY.md)。
