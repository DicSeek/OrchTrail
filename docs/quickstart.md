# Quickstart · Dispatch a live task with OrchRuntime

For the **offline simulation**, run `python demo.py` from this repository's root with Python 3.11+ alone. [English](../README.md#offline-demo) · [中文](../README.zh-CN.md#离线演示). The demo verifies local checks, saved receipts and reporting. It does not exercise OrchRuntime, Git worktrees or a live reviewer.

Before attempting a real task, run the read-only [environment doctor](doctor.md). It checks local prerequisites and configuration without dispatching work. Keep private configuration files and diagnostic output containing local paths out of commits.

The steps below **dispatch real work**. They use Windows PowerShell, [OrchRuntime `f1ebab7`](compatibility.md), a configured writer and a trusted Rust Git repository with a committed `README.md`, `Cargo.toml`, `Cargo.lock`, sources, working tests and rustfmt. Configure the independent reviewer for tasks that require it. See the [component map](ecosystem.md) for the roles. Workers run with local permissions and may contact a provider. Read the [trust boundaries](../SECURITY.md) first. Run commands from this workflow repository's root.

## 1. Register the repository

Copy [orch.example.toml](../examples/orch.example.toml) to a private local `orch.toml`. Replace the sample paths and worker settings, then point `repos.sample-rust.root` at the repository. Start with a fresh state directory for this example. Create the integration ref once from the intended baseline and leave it unchecked in all worktrees.

```powershell
git -C C:\path\to\sample-rust branch orch/integration HEAD
```

Keep credentials outside the TOML file and source repository. Follow the [upstream guide](https://github.com/DicSeek/orch-runtime/blob/f1ebab7b1156a22ad4b111db5ead216a3db0a114/README.md) for worker setup. Use the same config path and settings for `run`, `wait` and MCP. The example requests `rust_test` and `rust_fmt`, defined as command arrays in `repos.sample-rust.checks`. Its brief requires `key_only` second review, so configure an independent reviewer under `[workers.hydrogen]` before dispatch. Check the proposed README text manually because the Rust checks cannot verify its accuracy.

## 2. Dispatch the example task

Review `examples/task-brief.example.json`, then run from the directory containing the private config:

```powershell
$requestId = [guid]::NewGuid().ToString()
& 'C:\path\to\orch.exe' run `
  --config '.\orch.toml' `
  --brief-file '.\examples\task-brief.example.json' `
  --request-id $requestId
```

The first JSON line contains the durable `task_id` and `queued` status. Record that ID while `orch run` waits for a compact terminal receipt. If the client disconnects, open another PowerShell window and continue with the same ID rather than resubmitting:

```powershell
$taskId = '<task_id from the first JSON line>'
& 'C:\path\to\orch.exe' wait $taskId --config '.\orch.toml' --collect --timeout 600
```

Exit code `20` means the local wait expired. Wait again with the same ID. Compare the [synthetic receipts](../examples/receipts.sample.jsonl). The first task is `ready` with integration pending. The second is a separate fix with mandatory review. Its checks pass, but review is unavailable and `needs_brain` blocks integration. Confirm the receipt `id` matches the saved `task_id` and compare `second_review.candidate_oid` with the commit you intend to integrate. A changed candidate needs fresh evidence. Follow the [manual integration and release steps](manual-release.md) for the decision.

## 3. Validate the examples

To run the same checks as CI, use Python 3.11+ in a virtual environment. The schema dependency is only needed for the test suite.

```powershell
python -m pip install jsonschema==4.23.0
python -m unittest discover -s tests -v
```

## 4. Review a local cohort

Use `events.jsonl` beside the runtime database. Optionally save one terminal task receipt per line in private `receipts.jsonl`, excluding the initial `queued` line. The report uses only the ID, version, outcome and reason code. You can omit decision tokens and other details. Copy the header from [the CSV example](../examples/delivery-log.example.csv) to `delivery-log.csv`. Include rejected and accepted requirements once each. See [measurement rules](metrics.md) for missing values. Omit either optional argument if that file is unavailable.

```powershell
python .\tools\workflow_report.py --events C:\private\events.jsonl --receipts C:\private\receipts.jsonl --delivery-log .\delivery-log.csv
```

The report prints to stdout and writes no files or network requests. It reports runtime outcomes separately from requirement delivery. It cannot calculate first-pass closure from v1 terminal events because those events do not include access mode or attempt count.
