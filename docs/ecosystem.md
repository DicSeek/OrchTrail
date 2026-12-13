# OrchTrail · Component map / 项目关系

[English](../README.md) · [简体中文](../README.zh-CN.md) · [Live quickstart / 真实接入](quickstart.md)

**Offline / 离线** · `python demo.py` uses Python 3.11+ alone. It checks temporary files and reports synthetic evidence. 演示只需 Python 3.11+ 标准库，实际检查临时文件并汇总合成记录。

**Live / 真实派单** · OrchRuntime dispatches tasks, runs repository checks and saves receipts. OrchRuntime 负责派单、运行仓库检查并保存收据。OrchTrail 提供简报、验收规则和复盘工具。

```mermaid
flowchart TD
    Entry["OrchTrail · Task brief / 任务简报"] -->|Offline 离线| Demo["demo.py · Local simulation / 本地模拟"]
    Entry -->|Live 真实派单| Runtime["OrchRuntime"]
    Runtime --> Writer["Sol / Codex CLI · Writer / 实现"]
    Runtime --> Checks["Repository checks / 仓库检查"]
    Runtime -->|If required 按需| Review["Hydrogen / GemLatch · Review / 二审"]
    Checks -.-> Trace["TraceJIT · Optional / 可选"]
    Runtime -.-> Merge["MergeTX · Proposed / 计划中"]
    Runtime --> Evidence["Events and receipts / 事件与收据"]
    Demo -->|Synthetic 合成| Evidence
    Evidence --> Decision["Verify candidate and decide / 核对候选版本并决定是否集成"]
    Decision --> Delivery["Delivery log / 需求交付表"]
    Evidence --> Report["Local report / 本地报告"]
    Delivery --> Report
```

| Component / 组件 | Role and availability | 职责与接入状态 |
| --- | --- | --- |
| [OrchTrail](../README.md) | Entry point for briefs, acceptance rules, the offline demo and local reports. | 统一入口，组织简报、验收规则、离线演示和本地报告。 |
| [OrchRuntime `f1ebab7`](https://github.com/DicSeek/orch-runtime/tree/f1ebab7b1156a22ad4b111db5ead216a3db0a114) | Required for live dispatch. Persists task state, manages Git worktrees and collects evidence under the [pinned contract](compatibility.md). | 真实派单必需，按固定版本契约持久化任务、管理 Git 工作区、收取结果。 |
| Sol / Codex CLI | A configured writer is required for live edits. The [example](../examples/orch.example.toml) uses Sol. | 真实写任务需要另行配置执行器，示例使用 Sol。 |
| Hydrogen / [GemLatch](https://github.com/DicSeek/gemlatch) | Read-only analysis and independent review. When required, unavailable review blocks integration. | 只读分析与独立审阅。要求二审时，审阅不可用会阻断集成。 |
| [TraceJIT](https://github.com/DicSeek/tracejit) | Optional repository check. The live example uses Cargo tests and formatting. | 可选的仓库检查工具。真实接入示例使用 Cargo 测试和格式检查。 |
| [MergeTX](https://github.com/DicSeek/mergetx) | A proposed public API risk signal. The pinned runtime manages integration without this signal. | 拟用于评估公共接口变更风险。固定基线尚未接入，集成仍由运行时管理。 |

## Follow one change / 追踪一次修改

1. Match the event `task_id` to receipt `id`. 用任务 ID 关联[终态事件](../examples/events.sample.jsonl)和[收据](../examples/receipts.sample.jsonl)。
2. Compare `second_review.candidate_oid` with the intended commit. For required reviews, a mismatch or missing evidence blocks integration. 核对候选提交，必需的审阅证据缺失或版本不符时停止集成。
3. Follow the [manual integration and release runbook](manual-release.md). Record acceptance and release separately in the [delivery log](../examples/delivery-log.example.csv). 按手册决定集成和发布，将验收与发布结果分别记入需求交付表。`ready` 本身不代表已交付。
