![Personal AI Workflow · 从任务简报、隔离执行、检查审阅到人工集成与发布](docs/workflow-overview.svg)

<div align="center">

[![Validate examples](https://github.com/DicSeek/personal-ai-workflow/actions/workflows/validate-examples.yml/badge.svg?branch=main)](https://github.com/DicSeek/personal-ai-workflow/actions/workflows/validate-examples.yml)
[![Report · Python 3.11+](https://img.shields.io/badge/Report-Python%203.11%2B-287e73)](tools/workflow_report.py)
[![OrchRuntime · f1ebab7](https://img.shields.io/badge/OrchRuntime-f1ebab7-4865aa)](docs/compatibility.md)

**[离线试跑](#先用合成数据试跑)　·　[派发第一个任务](docs/quickstart.md)　·　[架构设计](docs/architecture.md)　·　[发布手册](docs/manual-release.md)**

</div>

**Personal AI Workflow** 是一套面向个人开发者的 AI 编码工作流。你写清目标、可改的文件和验收条件，AI 在独立的 Git 工作区里完成修改。回到电脑前，凭任务 ID 就能取回检查结果和审阅意见，决定这次改动是否值得合并。

本仓库提供任务模板、配置示例、发布手册和离线报告工具。实际派单由外部运行时 [OrchRuntime](https://github.com/DicSeek/orch-runtime/tree/f1ebab7b1156a22ad4b111db5ead216a3db0a114) 和本地执行器完成，示例环境为 Windows 和 PowerShell。

## 两次测试都通过了，该合并哪一次？

下面两份[示例收据](examples/receipts.sample.jsonl)里的 Rust 测试和格式检查都通过了。区别在于，第二个任务要求独立审阅，而当时审阅服务不可用。

| 任务 | 独立审阅 | 运行结果 | 你的下一步 |
| --- | --- | --- | --- |
| 补充安装说明 | 无需二审 | `ready` | 核对文档里的命令，再决定是否合并 |
| 修复代码 | 二审未完成 | `needs_brain` | 暂停合并，补齐同一提交的审阅证据 |

两份收据的 `finalize_state` 都是 `pending`。**`ready` 表示候选改动已通过本次验收，合并和发布仍需分别决定。**

## 先用合成数据试跑

在仓库根目录用 **Python 3.11+** 运行下面的命令。报告只用标准库，全程离线，无需模型账号或运行时。

```powershell
python tools/workflow_report.py `
  --events examples/events.sample.jsonl `
  --receipts examples/receipts.sample.jsonl `
  --delivery-log examples/delivery-log.example.csv
```

| 想知道什么 | 示例结果 | 怎么读 |
| --- | --- | --- |
| 任务卡在哪里？ | 3 个异常任务中有 1 个记录了原因 | 已知原因是二审不可用，其余两个原因未知 |
| 需求交付了吗？ | 2 个需求中接受了 1 个，该需求已发布 | 按需求计数，重试和子任务不会增加交付量 |
| 我花了多少时间？ | 全部需求平均 6 分钟，已接受需求平均 4 分钟 | 被拒绝的改动也占用了人工时间 |

这是合成数据的演示结果。要评估自己的工作流，可在本地填写[交付记录](examples/delivery-log.example.csv)，按[指标定义](docs/metrics.md)选取同一时间段的任务和需求。

## 在自己的仓库里使用

适合需要等待构建、跨会话跟进或独立审阅的任务。一次性小改动可以只用[简报模板](templates/task-brief.md)里的验收清单。

1. **配置仓库。** 按[快速开始](docs/quickstart.md)准备 OrchRuntime 和执行器，在[本地配置](examples/orch.example.toml)中登记目标仓库、集成分支和检查命令。
2. **限定范围。** [示例简报](examples/task-brief.example.json)允许读取 `Cargo.toml`，只允许修改 `README.md`。把测试和格式检查的名称填入 `checks`，实际命令保留在仓库配置中。
3. **取回结果。** `orch run` 会先返回任务 ID。客户端断线后，用原 ID 调用 `orch wait --collect`，避免重复派单。
4. **决定是否发布。** 核对候选提交、检查结果和必要的二审意见。批准后先合入 `orch/integration`，再按[发布手册](docs/manual-release.md)验证集成结果，手动快进本地 `main`。

> [!IMPORTANT]
> `key_only` 根据路径、文件数量和改动规模触发二审，可能漏掉只改一行的公共接口变更。涉及兼容性时，建议将 `second_review` 设为 `always`，由人决定是否合并。

## 深入了解

| 主题 | 资料 |
| --- | --- |
| 规划、执行与审阅如何分工 | [架构与实现状态](docs/architecture.md) · [阶段决策](docs/decisions/2026-12-11-phase3-closeout.md) |
| 哪些字段可以提交或导出 | [版本兼容性](docs/compatibility.md) · [任务简报 Schema](schemas/task-brief-v1.schema.json) · [终态事件 Schema](schemas/terminal-event-v1.schema.json) |
| 如何衡量交付质量 | [历史样本与指标口径](docs/metrics.md) · [终态事件示例](examples/events.sample.jsonl) · [报告源码](tools/workflow_report.py) |
| 哪些信息应留在本地 | [执行权限与隐私说明](SECURITY.md) |

<details>
<summary><strong>本地运行与 GitHub Actions 相同的校验</strong></summary>

在 Python 虚拟环境中运行以下命令。`jsonschema` 只用于校验，生成报告无需安装。

```powershell
python -m pip install jsonschema==4.23.0
python -m unittest discover -s tests -v
```

[持续集成](.github/workflows/validate-examples.yml)会检查示例配置、简报与收据的一致性，验证文档链接和报告统计，再运行一次完整的离线示例。

</details>
