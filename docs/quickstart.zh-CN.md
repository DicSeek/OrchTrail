# 快速开始 · 使用 OrchRuntime 派发真实任务

## 先选体验方式

离线演示只需要 Python 3.11+ 标准库：在仓库根目录运行 `python demo.py`。它会验证本地检查、收据保存和报告；不会运行 OrchRuntime、Git 工作区或真实审阅器。

真实派单会运行本机配置的工作进程与检查命令。它们拥有当前用户的系统权限，可能访问网络或产生费用。开始前先阅读[信任边界](../SECURITY.md)，并在临时测试仓库完成验证。

## 运行环境诊断

先运行只读诊断，它不会派单、运行验收命令或连接网络：

```powershell
python .\tools\doctor.py --config .\orch.toml
```

默认读取仓库根目录的 `orch.toml` 和随项目提供的示例简报。可以用 `--brief` 指定要核对的简报，使用 `--runtime` 指定本机 `orch.exe`。不要把私人配置、原始输出或包含本机路径的内容提交到仓库。完整检查项和错误修复指引见[环境诊断](doctor.md)。

离线演示与真实接入依赖分开报告。即使 OrchRuntime 或真实任务配置缺失，`python demo.py` 仍可独立运行。

## 真实接入步骤

1. 按 [OrchRuntime `f1ebab7`](compatibility.md) 准备本地运行时、写入执行器，以及任务要求的独立审阅器。
2. 将 [配置示例](../examples/orch.example.toml) 复制到私有的 `orch.toml`，替换路径、执行器设置，并登记独立测试仓库。示例简报要求 `key_only` 二审，因此派单前还需在 `[workers.hydrogen]` 中配置独立审阅器。
3. 准备干净的测试仓库和集成分支，确认简报请求的检查名称都已登记。不要将业务仓库主分支用作首次试跑目标。
4. 使用[英文快速开始](quickstart.md)中的 `orch run` 命令提交一项低风险修改，保存返回的任务 ID。确认收据 ID 相同、检查结果符合预期、候选提交只改了授权文件。
5. 如果客户端断线，使用原任务 ID 运行 `orch wait <id> --config <path> --collect` 找回收据，不要重新派发。

外部真实派单和独立试用尚未在此版本记录为已完成。完成后请使用[首次真实任务记录模板](first-use-record.template.md)留存脱敏摘要、运行时版本、执行器、候选提交和试用观察。
