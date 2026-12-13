# OrchTrail · Personal AI Workflow

**Trace the work. Verify the change.**　[简体中文](README.zh-CN.md) · [Release v0.2.0](https://github.com/DicSeek/OrchTrail/releases/tag/v0.2.0) · [MIT License](LICENSE) · [Component map](docs/ecosystem.md) · [Live quickstart](docs/quickstart.md) · [Environment doctor](docs/doctor.md)

You give an AI agent two changes to make. Your client disconnects. When you return, both changes have passed their checks. **Which one can you consider merging?**

OrchTrail is a local-first workflow for individual developers. Retrieve each receipt by task ID, inspect the exact candidate and verify its review evidence.

## Offline demo

Run this from the repository root with **Python 3.11+**. It uses only the standard library. No network, Git, model account or project of your own is required.

```sh
python demo.py
```

`OFFLINE SIMULATION` runs local file checks and report code on synthetic files generated from task briefs. Model responses, review services, human decisions and branch updates are simulated. The demo cleans up its temporary directory on exit.

<a name="两次测试都通过了该合并哪一次"></a>

## Both passed. Which can you consider merging?

Compare the first two tasks. They reproduce the key decision fields in the [sample receipts](examples/receipts.sample.jsonl). The samples show passing Rust tests and formatting checks. The demo itself needs no Cargo installation.

| Task | Independent review | Outcome | Your next step |
| --- | --- | --- | --- |
| `example-task-001` | `not_required` | `ready` | Inspect the README diff and installation commands before approving integration. |
| `example-task-002` | `inconclusive` | `needs_brain` | Stop. `second_review_unavailable` means a required review is missing. |

Both receipts start with `finalize_state` set to `pending`. **`ready` still needs an integration decision.** Only 001 receives simulated approval and integration. It remains unreleased. For 002, obtain review evidence for the exact candidate. Compare `second_review.candidate_oid` with the commit you intend to merge. If it changes, repeat the review.

Three more tasks show what happens when work goes off course.

- **003 · Repair.** Two checks and one repair produce a single terminal event for the same task.
- **004 · Scope violation.** An unauthorized change to `src/lib.rs` blocks integration. The baseline stays intact.
- **005 · Recovery.** After dropping the in-memory session, the demo reloads the same receipt from disk by its original task ID without rerunning the task. This verifies local persistence only. See [live recovery](docs/quickstart.md) for a real client disconnect.

The report counts five distinct tasks. The delivery log records only 001 and leaves unknown values blank. Keep this run separate from the static examples below and the [historical cohort](docs/metrics.md).

<a name="先用合成数据试跑"></a>

## Report on static examples

To explore the existing data directly, run this PowerShell command at the repository root. It has the same prerequisites as the offline demo.

```powershell
python tools/workflow_report.py `
  --events examples/events.sample.jsonl `
  --receipts examples/receipts.sample.jsonl `
  --delivery-log examples/delivery-log.example.csv
```

| Question | Sample result | Interpretation |
| --- | --- | --- |
| What blocked progress? | 1 of 3 failures has a recorded reason. | Required review was unavailable. Two reasons are unknown. |
| Did the work ship? | 1 of 2 requirements was accepted and released. | Count each requirement once, regardless of retries or subtasks. |
| How much time did I spend? | 6 minutes on average overall, 4 for accepted work. | Rejected changes also cost hands-on time. |

For your own measurements, fill in a private [delivery log](examples/delivery-log.example.csv) and select tasks and requirements from the same period using the [measurement rules](docs/metrics.md).

<a name="在自己的仓库里使用"></a>

## Check live setup

Before preparing a live task, run the read-only environment doctor. It does not dispatch work, execute configured checks or connect to the network. The offline demo remains usable without live components.

```powershell
python .\tools\doctor.py --config .\orch.toml
```

See the [doctor guide](docs/doctor.md), [live quickstart](docs/quickstart.md), and [first-use evidence template](docs/first-use-record.template.md). Real task execution and independent first-use observations still need to be recorded after an actual trial.

> **v0.2.0 field status:** the diagnostic and setup guidance are released. Real OrchRuntime dispatch/recovery and an independent first-time user trial have not yet been verified; see the [release notes](docs/release-v0.2.0.md).

## Use your own repository

OrchTrail provides templates, configuration examples, a release runbook and offline tools. [OrchRuntime `f1ebab7`](https://github.com/DicSeek/orch-runtime/tree/f1ebab7b1156a22ad4b111db5ead216a3db0a114) dispatches live tasks to a local worker in an isolated Git worktree. The live example uses Windows and PowerShell.

Use this path for long builds, work spanning multiple sessions or independent reviews. For a small change, the [brief checklist](templates/task-brief.md) may be enough.

1. **Configure the repository.** Follow the [quickstart](docs/quickstart.md) to prepare OrchRuntime and workers. Register the repository, integration branch and check commands in a [private config](examples/orch.example.toml).
2. **Set the scope.** The [sample brief](examples/task-brief.example.json) allows reading `Cargo.toml` and editing only `README.md`. Put check names in `checks` and their commands in the repository configuration.
3. **Collect results.** Save the task ID returned by `orch run`. After a disconnect, use `orch wait <id> --config <path> --collect` with that same ID to avoid duplicate dispatch.
4. **Decide whether to release.** Verify the candidate, checks and required review. After approval, integrate into `orch/integration`. Follow the [release runbook](docs/manual-release.md) to validate the result and manually fast-forward local `main`.

> [!IMPORTANT]
> `key_only` uses paths, file count and change size. It can miss a one-line public interface change. For compatibility-sensitive work, set `second_review` to `always` and decide manually whether to merge.

<a name="深入了解"></a>

## Further reading

| Topic | Resources |
| --- | --- |
| Planning, execution and review | [Architecture](docs/architecture.md) · [Phase decisions](docs/decisions/2026-12-11-phase3-closeout.md) |
| Inputs and exports | [Compatibility](docs/compatibility.md) · [Brief schema](schemas/task-brief-v1.schema.json) · [Terminal event schema](schemas/terminal-event-v1.schema.json) |
| Delivery quality | [Metrics and historical samples](docs/metrics.md) · [Sample events](examples/events.sample.jsonl) · [Report code](tools/workflow_report.py) |
| Execution permissions and privacy | [Security](SECURITY.md) |
| Contributing and releases | [Contributing](CONTRIBUTING.md) · [Source and permissions audit](docs/permissions-audit.md) · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md) · [v0.2.0 release notes](docs/release-v0.2.0.md) · [v0.1.0 release notes](docs/release-v0.1.0.md) |

OrchTrail-authored materials are licensed under the [MIT License](LICENSE). External projects and third-party materials retain their own terms; see [third-party notices](THIRD_PARTY_NOTICES.md) and the [source and permissions audit](docs/permissions-audit.md).

[![Validate examples](https://github.com/DicSeek/OrchTrail/actions/workflows/validate-examples.yml/badge.svg?branch=main)](https://github.com/DicSeek/OrchTrail/actions/workflows/validate-examples.yml)

<details>
<summary><strong>Run the CI checks locally</strong></summary>

Use a Python virtual environment. Only the test suite needs `jsonschema`. The demo and report use the standard library.

```powershell
python -m pip install jsonschema==4.23.0
python -m unittest discover -s tests -v
```

[CI](.github/workflows/validate-examples.yml) checks configuration, briefs, receipts, documentation links and report statistics, and runs the offline demo.

</details>
