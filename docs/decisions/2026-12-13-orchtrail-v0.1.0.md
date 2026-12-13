# OrchTrail · V0.1.0 项目重置书

**Personal AI Workflow**

*A local-first, verifiable software engineering workflow for AI agents.*

一套面向个人开发者、本地优先、可验证、可恢复、可度量的 AI 软件工程工作流。

| 项目 | 决定 |
| --- | --- |
| 文档日期 | 2026-12-13 |
| 版本状态 | V0.1.0 立项草案，尚未发布 |
| 产品名 | **OrchTrail**，对外使用 **OrchTrail · Personal AI Workflow** |
| 仓库 | 保留 [DicSeek/personal-ai-workflow](https://github.com/DicSeek/personal-ai-workflow) 的地址、历史与已有链接 |
| 起点 | [工作流仓库 `9262612`](https://github.com/DicSeek/personal-ai-workflow/tree/92626122c7e7ee050a8550beaa81f47dc9d64c2c) · [OrchRuntime `f1ebab7`](../compatibility.md) |

## 1. 首版要解决的问题

一个开发者把两项修改交给 AI，离开电脑后客户端断线。回来时，两项测试都通过了，其中一项缺少必需的独立审阅。开发者怎样找回原任务，确认审阅对应哪次修改，决定哪项可以继续？

**首版目标是让第一次接触项目的人，在一分钟内用本地演示找出答案。** 计时从已准备好 Python 和仓库后输入命令开始，到看到两项不同的处理决定及其依据为止。另请一名未参与开发的人试用，记录他能否独立解释原因，以及卡在哪一步。

这次重置保留已有运行时接口、收据样例和报告工具。首页从上述交付决策讲起，演示让读者复现，接入指南再带读者用自己的仓库验证。

### 为什么叫 OrchTrail

`Orch` 取自 orchestration，与负责调度执行的 OrchRuntime 呼应。`Trail` 取自 audit trail，指从任务简报、候选提交、检查结果到人工决定留下的记录。开发者可以沿着记录查清任务要求、合并依据和最终发布状态。

中文短句为 **“从任务到交付，每一步都有据可查。”** 英文短句为 **“Trace the work. Verify the change.”** `Personal AI Workflow` 继续作为描述性副标题。GitHub 公开仓库名称初查未发现完全同名项目，商标、域名与软件包名尚未核验。

## 2. 从哪里开始

| 当前已核实 | V0.1.0 要补齐 |
| --- | --- |
| [首页](../../README.md)展示了两张收据和一张流程图 | 增加中英文对等入口，解释各仓库如何协作 |
| [离线报告](../../tools/workflow_report.py)可以读取已有事件、收据和交付表 | 从简报开始模拟执行，让读者看到记录如何产生 |
| [现有测试](../../tests/)共 14 项，覆盖示例、链接和报告 | 覆盖五种模拟场景、恢复后去重及错误处理 |
| [真实任务指南](../quickstart.md)依赖外部运行时和执行器 | 将离线体验与真实接入分开，写明每种体验能证明什么 |
| [安全说明](../../SECURITY.md)记录了当前授权状态 | 维护者确定许可范围后，统一许可证、首页与贡献说明 |

## 3. P0 一 · 让读者看懂项目关系

```mermaid
flowchart TD
    Person[个人开发者] --> Entry[OrchTrail · 简报与验收规则]
    Entry -->|离线体验| Demo[本地模拟器 · 计划新增]
    Entry -->|真实任务| Runtime[OrchRuntime]
    Runtime --> Writer[Sol / Codex CLI · 实现]
    Runtime --> Checks[仓库检查命令]
    Runtime -->|按需二审| Review[Hydrogen / GemLatch]
    Checks -. 可选命令 .-> Trace[TraceJIT]
    Runtime -. 预留风险信号 .-> Merge[MergeTX]
    Runtime --> Evidence[任务事件与收据]
    Demo -->|合成记录| Evidence
    Evidence --> Decision[开发者核对候选提交并决定是否集成]
    Evidence --> Report[本地复盘报告]
    Decision -->|另行记录验收和发布结果| Log[需求交付表]
    Log --> Report
```

| 组件 | 在本项目中的职责 | 首版接入状态 |
| --- | --- | --- |
| OrchTrail | 组织任务简报、演示、验收指南与复盘报告 | 统一入口，离线体验只依赖 Python 标准库 |
| [OrchRuntime](https://github.com/DicSeek/orch-runtime/tree/f1ebab7b1156a22ad4b111db5ead216a3db0a114) | 持久化调度、Git 工作区、运行检查、收取结果 | 真实派单必需，按[固定版本契约](../compatibility.md)接入 |
| Sol / Codex CLI | 在指定范围内完成写任务 | 真实写任务示例使用，本地另行配置 |
| Hydrogen / [GemLatch](https://github.com/DicSeek/gemlatch) | 只读分析与独立审阅 | 示例包含配置。要求二审时，审阅不可用会阻断集成 |
| [TraceJIT](https://github.com/DicSeek/tracejit) | 可选的仓库检查工具 | 当前样例使用 Cargo 测试与格式检查 |
| [MergeTX](https://github.com/DicSeek/mergetx) | 评估公共接口变更风险的候选工具 | 固定基线未接入该风险信号，集成仍由运行时管理 |

**验收**　中英文首页都能进入同一份生态说明。图中保留离线与真实两条路径，用文字区分必需、可选和计划中的能力。新读者能指出离线演示的唯一环境依赖，以及真实派单由哪个项目负责。

## 4. P0 二 · 一条命令体验五种结果

以下是拟定的首版接口。当前可用的命令见[离线报告示例](../../README.md#先用合成数据试跑)。

```powershell
python demo.py
```

用户在仓库根目录运行命令，唯一环境依赖为 Python 3.11 或更高版本。默认依次运行五个场景，无需输入、联网、Git、模型账号或用户仓库。启动时明确显示 `OFFLINE SIMULATION`。在临时目录里处理合成文件，使用真实的本地检查和报告代码。模型回答、审阅服务、人工决定和分支更新均为模拟，输出逐项标明。结束时清理临时数据。

| 场景 | 演示动作 | 可以核对的结果 |
| --- | --- | --- |
| ① 正常交付 | 仅修改样例 README，检查通过，记录模拟批准 | `ready` 时仍为 `pending`。批准后才显示模拟集成，发布状态单列 |
| ② 二审不可用 | 对照第一项，同样通过检查，强制二审却无法完成 | `needs_brain`，原因 `second_review_unavailable`，无集成记录 |
| ③ 检查失败后修复 | 首次遗漏必填内容，按检查结果修复一次 | 两次检查、一次修复、同一个任务 ID、仅一条终态事件 |
| ④ 修改超出范围 | 提交候选变更时额外包含未授权的样例文件 | 列出越界路径，拒绝集成，基线内容保持不变 |
| ⑤ 断线后取回结果 | 保存任务 ID 和本地状态，销毁内存会话后重新加载 | 使用原 ID 取得同一收据，无重复派单、重复执行或重复计数 |

### 第一轮可交付成果

先复现[现有两份收据](../../examples/receipts.sample.jsonl)的关键字段。下面是拟定的命令行输出节选，供开发和验收时对照。

```text
OFFLINE SIMULATION    01–02 / 05

Task              Checks   Review          Outcome       Decision
example-task-001  pass     not_required    ready         pending
example-task-002  pass     inconclusive    needs_brain   pending

001  Inspect the README diff before approving integration.
002  Stop integration. Reason: second_review_unavailable
```

第二项在测试通过后仍然停下，读者能直接看到缺失的审阅证据。接着让模拟审批只处理第一项，检查第二项始终没有集成记录。

### 如何判断演示可信

- **验证结果。** 让检查函数读取实际生成的文件。改变文件内容或审阅条件，处理结果也要改变。模拟器只在预期结果与实际结果相符时返回退出码 `0`，意外放行或重复记账返回非零。
- **验证证据。** 复用[简报 Schema](../../schemas/task-brief-v1.schema.json)、[终态事件 Schema](../../schemas/terminal-event-v1.schema.json) 和[报告工具](../../tools/workflow_report.py)。事件 `task_id` 与收据 `id` 一致。审阅与候选版本不匹配时停止集成。
- **验证统计。** 五个场景对应五个任务。同一任务的修复次数与执行次数单列。接受、发布、回归和人工时间来自需求交付表，未知数据留空。演示数据与[历史样本](../metrics.md)分开呈现。
- **验证边界。** 在禁用网络、无模型配置的环境运行两次，核对结果稳定、临时目录已清理、工作树无新增改动。模拟恢复只证明本地演示的状态读写，真实调度器恢复留给后续集成测试。

## 5. P0 三 · 双语入口与开源授权

1. 将 `README.md` 设为英文入口，保留完整中文内容到 `README.zh-CN.md`。两页首屏互链，使用同一命名、命令、运行时基线与模拟声明。先迁移现有中文锚点和反向链接，再调整首页语言。
2. 补充 `CONTRIBUTING.md`、`CHANGELOG.md`、`ROADMAP.md` 和问题反馈模板。贡献指南提供最小验证命令，问题模板提醒移除真实日志、令牌和本地路径。
3. 建议本仓库自有代码、模板和文档采用 MIT，具体许可范围与权利人署名由维护者确定。核对第三方材料来源，外部仓库继续适用各自许可证。确定后再添加 `LICENSE`，并同步两份首页和安全说明。

## 6. 实施顺序与发布验收

| 顺序 | 本次交付 | 完成证据 |
| --- | --- | --- |
| 1 | 确认命名和生态图，整理中英文页面结构 | 两条使用路径均能从首页找到，链接指向正确仓库 |
| 2 | 先做正常交付与二审阻断两个场景 | 同样的检查结果产生不同的集成决定，可查看原因和候选版本 |
| 3 | 增加修复、越界与恢复，接入现有报告 | 五项场景独立可测，报告无重复计数，异常放行会让测试失败 |
| 4 | 完成双语文档、许可与贡献说明，接入 CI | Windows 和 Ubuntu 的干净环境都能运行离线演示与测试，保存运行链接 |
| 5 | 独立试用并整理发行说明 | 记录首次运行耗时、试用者的判断和遇到的问题，修复阻碍使用的问题后再发布 `v0.1.0` |

### 发布前逐项留证

- [ ] 在干净检出中运行 `python demo.py`，记录环境、提交号、耗时与五个场景的输出摘要。
- [ ] 运行 `python -m unittest discover -s tests -v`，保留原有测试与新增测试的结果。
- [ ] 验证修改候选版本后旧审阅失效，检查失败达到重试上限时仍保持阻断。
- [ ] 核对中文和英文的示例命令、链接、许可与安装要求，公开内容只使用合成或已审阅的脱敏数据。
- [ ] 由首次试用者说明哪次变更可进入合并评估、哪次被阻断，以及如何用原任务 ID 找回结果。
- [ ] 发行说明列出已验证环境、外部依赖、模拟范围和已知限制，对照通过 CI 的同一提交创建版本标签。

### 留给后续版本

V0.2 优先根据试用记录改进真实接入与环境诊断。V0.3 再验证真实进程中断、工作区隔离与集成冲突。成本收益对照、可视化看板和真实运行时的跨平台支持另行评估。首版只报告可复现的演示结果，节省时间或降低回归率的结论需要真实任务对照数据。
