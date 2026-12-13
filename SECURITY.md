# Security and permissions / 安全与公开范围

Use synthetic examples in public reports. Keep real logs, prompts, private code, credentials and local paths private. Report sensitive issues through [GitHub private reporting](https://github.com/DicSeek/OrchTrail/security/advisories/new). If unavailable, request a private channel without disclosing details. Report external tool issues upstream.

`python demo.py` uses temporary synthetic files. Real workers and checks run with local permissions. Only use trusted repositories and commands. Git worktrees do not provide a sandbox.

OrchTrail-authored materials are licensed under the [MIT License](LICENSE). External projects and third-party materials retain their own terms; see [third-party notices](THIRD_PARTY_NOTICES.md) and the [permissions audit](docs/permissions-audit.md).

## 中文

本项目记录个人工作流，实际执行由外部运行时和本地工具完成。执行器通常继承本地用户权限，Git worktree 与进程回收不是安全沙箱。只在理解并信任仓库及验收命令的前提下执行。

公开示例使用合成数据。原始任务日志、提示词、源代码片段、完整台账、账号配置、密钥和本机部署路径应保留在本地。提交前检查新增内容及 Git 历史。

发现安全问题时，请尝试使用 [GitHub 私密安全公告](https://github.com/DicSeek/OrchTrail/security/advisories/new) 联系维护者；如果该入口不可用，可先通过不含敏感细节的公开 issue 请求私下联系方式。不要在公开 issue 中粘贴漏洞细节、凭证或其他敏感值。外部运行时的软件漏洞应向对应项目报告。

OrchTrail 自有内容采用 [MIT 许可证](LICENSE)。外部项目与第三方材料遵循各自条款，详见[第三方声明](THIRD_PARTY_NOTICES.md)和[来源与许可审计](docs/permissions-audit.md)。
