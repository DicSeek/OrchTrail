# Contributing to OrchTrail

For a confusing step or an unexpected outcome, share the smallest synthetic reproduction using the [feedback template](.github/ISSUE_TEMPLATE/feedback.md). English and Chinese are welcome. Follow [SECURITY.md](SECURITY.md) for sensitive reports.

## Local checks

From the repository root with Python 3.11 or newer, run the standard-library demo first. The test suite also needs `jsonschema`. Install it in a virtual environment.

```sh
python demo.py
python -m pip install jsonschema==4.23.0
python -m unittest discover -s tests -v
```

Run the demo twice. Check that both outputs agree and that the checkout stays clean. [CI](.github/workflows/validate-examples.yml) also runs the standalone report on the synthetic fixtures.

Keep the [English](README.md) and [Chinese](README.zh-CN.md) commands, prerequisites and limitations in sync. For contract changes, update the [compatibility notes](docs/compatibility.md), schemas, synthetic examples and tests together. Describe the changed behavior and which checks you ran.

## Sources and permissions

No license has been declared. MIT is a proposal pending maintainer confirmation of scope and copyright holders. Discuss permissions with the maintainer before contributing code or republishing material.

| Material | Source and scope |
| --- | --- |
| Task template, Python tools, tests and workflow artwork | Recorded in this repository's history. The [SVG](docs/workflow-overview.svg) uses local shapes and system font names. It embeds no font files. |
| Brief and events | The schemas and synthetic fixtures describe the [pinned OrchRuntime interface](docs/compatibility.md). |
| Runtime configuration | [Our example](examples/orch.example.toml) shares worker settings and check definitions with the [upstream example](https://github.com/DicSeek/orch-runtime/blob/f1ebab7b1156a22ad4b111db5ead216a3db0a114/orch.example.toml). OrchRuntime declares [`GPL-3.0-only`](https://github.com/DicSeek/orch-runtime/blob/f1ebab7b1156a22ad4b111db5ead216a3db0a114/Cargo.toml). Confirm permission and attribution for the shared material separately before including it in any MIT grant. |
| Historical figures | [Reviewed aggregates](docs/metrics.md) from a personal ledger. Keep the underlying records private and separate from demo output. |
| External projects and services | The runtime, workers, CI actions, test dependency and hosted badges are referenced separately. Their own terms apply. |

This inventory records observed sources. The maintainer still needs to confirm rights and attribution for the intended distribution. Include the origin and license of any proposed third-party material.

## 中文摘要

欢迎用中文反馈。请仅使用合成数据，移除日志、令牌和本地路径。先运行上面的演示与测试命令，再同步两份首页。仓库尚未声明许可证，MIT 仍是提议，待维护者确认许可范围与权利人。外部项目各自适用其许可条款。OrchRuntime `f1ebab7` 声明 `GPL-3.0-only`，本项目配置示例中的相同内容需要单独核对授权与署名。
