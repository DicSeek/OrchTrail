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

OrchTrail-authored materials are licensed under the [MIT License](LICENSE). External projects and third-party materials retain their own terms; see [third-party notices](THIRD_PARTY_NOTICES.md) and the [source and permissions audit](docs/permissions-audit.md).

| Material | Source and scope |
| --- | --- |
| Project code, tests, docs, artwork, templates, schemas and synthetic fixtures | MIT-licensed when authored for OrchTrail; see the [permissions audit](docs/permissions-audit.md) and [third-party notices](THIRD_PARTY_NOTICES.md). |
| Runtime configuration | The [OrchTrail example](examples/orch.example.toml) is independently written and uses OrchRuntime interface field names. OrchRuntime declares [`GPL-3.0-only`](https://github.com/DicSeek/orch-runtime/blob/f1ebab7b1156a22ad4b111db5ead216a3db0a114/Cargo.toml); it is not included here. |
| Historical figures | Reviewed aggregates from a personal ledger. Keep underlying records private and outside public examples; see the [permissions audit](docs/permissions-audit.md). |
| External projects and services | Runtime, workers, CI actions, test dependency and hosted badges retain their own terms. |

This inventory records observed sources, not a legal determination. Include the origin and license of any proposed third-party material.

## 中文摘要

欢迎用中文反馈。请仅使用合成数据，移除日志、令牌和本地路径。先运行上面的演示与测试命令，再同步两份首页。OrchTrail 自有内容采用 [MIT 许可证](LICENSE)；外部项目和第三方材料遵循各自条款，见[第三方声明](THIRD_PARTY_NOTICES.md)及[来源与许可审计](docs/permissions-audit.md)。
