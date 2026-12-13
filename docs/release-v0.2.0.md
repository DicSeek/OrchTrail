# OrchTrail v0.2.0 · 环境诊断 / Environment Doctor

## 简体中文

OrchTrail v0.2.0 新增本地环境诊断，帮助你在准备真实任务前检查所需条件。没有安装 OrchRuntime 或私有配置时，离线演示仍可单独运行。

### 新增内容

- 运行 `python tools/doctor.py`，检查 Python、Git、本地 OrchRuntime 版本、仓库登记与目标 ref、检查名称、写入工作进程和必需的审阅器配置。
- 对缺少运行时或配置、仓库未登记、检查名称不匹配、缺少写入器或审阅器配置等问题提供修复提示。
- 提供中英文快速开始指南，以及用于记录真实任务和首次试用证据的脱敏样例与模板。
- 重写 OrchRuntime 配置样例，并为 OrchTrail 自有内容采用 MIT 许可。许可范围与第三方材料见 [LICENSE](../LICENSE)、[第三方声明](../THIRD_PARTY_NOTICES.md) 和[来源与许可审计](permissions-audit.md)。

### 验证结果与限制

- Python 3.13 下本地 43 项测试通过，依赖 `jsonschema==4.23.0`。
- 离线演示连续运行两次，输出一致。诊断工具在未安装 OrchRuntime、未提供本地配置的 Windows 环境中运行；离线条件通过，实时接入条件按预期失败。
- 尚未验证真实 OrchRuntime 派单或断线恢复；目前没有真实任务收据或候选提交作为验证证据。
- 尚未进行独立新手试用，相关可用性观察和复测仍待完成。
- 诊断工具仅读取本地运行时的 `--version` 输出，不核验可执行文件提交号是否符合兼容性固定版本。派单前需手动确认。
- v0.1.0 Git 历史中的旧配置样例与固定版本 OrchRuntime 的 GPL-3.0-only 示例存在文本重合。当前样例已替换；[第三方声明](../THIRD_PARTY_NOTICES.md)记录了这一历史情况。

接入步骤见[简体中文快速开始](quickstart.zh-CN.md)和[英文快速开始](quickstart.md)。详情见[实施与验证记录](decisions/2026-12-13-v011-v020-progress.md)。

## English

OrchTrail v0.2.0 adds a read-only local diagnostic for checking prerequisites before preparing a live task. The offline demo remains available without OrchRuntime or a private configuration.

## What's new

- Run `python tools/doctor.py` to check Python, Git, local OrchRuntime version reporting, repository registration and target ref, named checks, writer configuration and any required reviewer configuration.
- Get remediation guidance for missing runtime/configuration, unregistered repositories, mismatched check names, missing writer or reviewer settings, and incomplete repository registration.
- Follow bilingual quickstarts and use sanitized examples/templates to record field evidence.
- The configuration sample is independently rewritten for the documented OrchRuntime contract. The project now declares MIT for OrchTrail-authored materials; see [`LICENSE`](../LICENSE), [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md), and the [permissions audit](permissions-audit.md).

## Verification and limits

- The full local suite passes: 43 tests with Python 3.13 and `jsonschema==4.23.0`.
- The offline demo runs twice with identical output. The diagnostic was checked on a Windows environment without OrchRuntime or a local config; expected live setup checks fail while offline requirements pass.
- This release does not claim a successful real OrchRuntime task or disconnect recovery. No live task receipt/candidate was available for verification.
- An independent first-time user trial was not conducted. Its usability observations and retest remain outstanding.
- The diagnostic only reads a local runtime's `--version` response; it does not verify the executable commit against the documented compatibility pin. Verify that pin manually before dispatch.
- The v0.1.0 Git history contains an earlier configuration example with text overlap against the pinned GPL-3.0-only OrchRuntime example. The current sample replaces it, and [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md) records this history.

For setup instructions, see [English](quickstart.md) and [简体中文](quickstart.zh-CN.md). See the [implementation and validation record](decisions/2026-12-13-v011-v020-progress.md) for details.
