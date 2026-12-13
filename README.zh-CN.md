# OrchTrail · Personal AI Workflow

**从任务到交付，每一步都有据可查。**　[English](README.md) · [v0.2.0 正式版](https://github.com/DicSeek/OrchTrail/releases/tag/v0.2.0) · [MIT 许可证](LICENSE) · [项目关系](docs/ecosystem.md) · [真实接入](docs/quickstart.zh-CN.md) · [环境诊断](docs/doctor.md)

你把两项修改交给 AI，离开后客户端断线。回来时，两项检查都通过了。**哪一项可以考虑合并？**

OrchTrail 是面向个人开发者的本地优先工作流。你可以按任务 ID 找回收据，核对改动范围、候选版本和审阅结果。

## 离线演示

在本仓库根目录运行。只需 **Python 3.11+ 标准库**，无需联网、Git、模型账号或自己的项目。

```sh
python demo.py
```

`OFFLINE SIMULATION` 表示演示从简报生成合成文件，实际运行本地文件检查和报告代码。模型回答、审阅服务、人工决定和分支更新均为模拟。临时目录在结束时清理。

## 两次测试都通过了，该合并哪一次？

先对照演示的前两项。它们复现了两份[示例收据](examples/receipts.sample.jsonl)的关键决策字段。示例收据里的 Rust 测试和格式检查均通过，演示本身无需 Cargo。

| 任务 | 独立审阅 | 运行结果 | 你的下一步 |
| --- | --- | --- | --- |
| `example-task-001` | `not_required` | `ready` | 核对 README 差异和安装命令，再决定是否合并 |
| `example-task-002` | `inconclusive` | `needs_brain` | 暂停合并。`second_review_unavailable` 表示必需的二审不可用 |

两份收据的 `finalize_state` 起初都是 `pending`。**`ready` 仍需决定是否集成。** 只有 001 获得模拟批准并模拟集成，尚未发布。002 必须补齐同一候选版本的审阅证据。核对 `second_review.candidate_oid`，候选提交变更后需重新审阅。

接下来检查另外三个任务。

- **003 修复。** 同一个任务检查两次、修复一次，只产生一条终态事件。
- **004 越界。** 候选改动包含未授权的 `src/lib.rs`，拒绝集成，基线不变。
- **005 恢复。** 丢弃内存会话后，用原任务 ID 从磁盘取回相同收据，无需重新执行。这只验证演示的本地读写，真实派单断线后按[接入指南](docs/quickstart.md)取回结果。

报告按任务 ID 统计五个任务。需求交付表只记录 001，未知数据留空。评估自己的工作流时，分别统计演示数据、下方静态样例和[历史样本](docs/metrics.md)。

## 先用合成数据试跑

如只想了解报告，可以直接读取已有样例。在仓库根目录用 PowerShell 运行，依赖与离线演示相同。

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

## 先检查真实接入环境

在准备运行时和工作进程后，先运行只读诊断。它不会派单、执行检查命令或联网；缺少实时组件时，离线演示仍可单独运行。

```powershell
python .\tools\doctor.py --config .\orch.toml
```

详见[诊断结果与修复步骤](docs/doctor.md)和[真实接入快速开始](docs/quickstart.zh-CN.md)。首次真实任务及独立试用尚待实际执行，完成后可按[试用记录模板](docs/first-use-record.template.md)记录脱敏证据。

> **v0.2.0 实测状态：**诊断工具与接入文档已发布；真实 OrchRuntime 派单/恢复和独立新手试用尚未验证。详见[v0.2.0 发布说明](docs/release-v0.2.0.md)。

## 在自己的仓库里使用

![Personal AI Workflow · 从任务简报、隔离执行、检查审阅到人工集成与发布](docs/workflow-overview.svg)

本仓库提供任务模板、配置示例、发布手册和离线工具。实际派单由外部运行时 [OrchRuntime `f1ebab7`](https://github.com/DicSeek/orch-runtime/tree/f1ebab7b1156a22ad4b111db5ead216a3db0a114) 负责，本地执行器在独立 Git 工作区完成修改。示例环境为 Windows 和 PowerShell。

适合需要等待构建、跨会话跟进或独立审阅的任务。一次性小改动可以只用[简报模板](templates/task-brief.md)里的验收清单。

1. **配置仓库。** 按[快速开始](docs/quickstart.md)准备 OrchRuntime 和执行器，在[本地配置](examples/orch.example.toml)中登记目标仓库、集成分支和检查命令。
2. **限定范围。** [示例简报](examples/task-brief.example.json)允许读取 `Cargo.toml`，只允许修改 `README.md`。把测试和格式检查的名称填入 `checks`，实际命令保留在仓库配置中。
3. **取回结果。** `orch run` 会先返回任务 ID。客户端断线后，用原 ID 调用 `orch wait <id> --config <path> --collect`，避免重复派单。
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
| 如何参与和跟进版本 | [贡献指南](CONTRIBUTING.md) · [来源与许可审计](docs/permissions-audit.md) · [更新记录](CHANGELOG.md) · [路线图](ROADMAP.md) · [v0.2.0 发布说明](docs/release-v0.2.0.md) · [v0.1.0 发布说明](docs/release-v0.1.0.md) |

OrchTrail 自有内容采用 [MIT 许可证](LICENSE)。外部项目和第三方材料遵循各自的许可条款，详见[第三方声明](THIRD_PARTY_NOTICES.md)和[来源与许可审计](docs/permissions-audit.md)。

[![校验示例](https://github.com/DicSeek/OrchTrail/actions/workflows/validate-examples.yml/badge.svg?branch=main)](https://github.com/DicSeek/OrchTrail/actions/workflows/validate-examples.yml)

<details>
<summary><strong>本地运行与 GitHub Actions 相同的校验</strong></summary>

在 Python 虚拟环境中运行以下命令。`jsonschema` 只用于测试，离线演示和报告无需安装。

```powershell
python -m pip install jsonschema==4.23.0
python -m unittest discover -s tests -v
```

[持续集成](.github/workflows/validate-examples.yml)会检查示例配置、简报与收据的一致性，验证文档链接和报告统计，并运行离线演示。

</details>
