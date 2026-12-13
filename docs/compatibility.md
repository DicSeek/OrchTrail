# Runtime Compatibility

This repository documents a workflow around an external runtime. Its examples target OrchRuntime commit [`f1ebab7b1156a22ad4b111db5ead216a3db0a114`](https://github.com/DicSeek/orch-runtime/tree/f1ebab7b1156a22ad4b111db5ead216a3db0a114), reviewed on 2026-12-12. They are not a claim that every newer local build has identical behavior.

## Verified contracts

- Task input uses `schema_version: 1` and a strict JSON object. Unknown fields are rejected.
- The task brief uses named repository checks. Check names must exist in the matching repository configuration.
- The CLI form is `orch run --config <path> --brief-file <path> --request-id <UUID>`. It prints a durable queued ID before waiting for a terminal receipt.
- `orch wait <id> --config <path> --collect` collects the existing task; do not resubmit it with a new request ID after a client disconnect.
- The runtime's v1 JSONL terminal event fields are represented by `schemas/terminal-event-v1.schema.json`. Schema additions are allowed so newer exporters can extend events without breaking older consumers.
- The event `duration_ms` is execution plus validation time recorded in the ledger. It is not submission-to-release wall-clock time.

The [brief schema](../schemas/task-brief-v1.schema.json) catches common path mistakes and unknown fields. OrchRuntime still checks OS-specific path rules, reserved names, glob syntax, timeouts and repository policy. Event `effort` permits more historical values than brief `effort`. The exporter uses the latest execution worker, while the receipt can name the last reviewer. Join by `task_id` and receipt `id`.

## Not covered by this baseline

Newer local OrchRuntime builds may add failure taxonomies, reviewer-channel metadata, API-risk signals, task-kind effort defaults, or a promotion command. Check the exact runtime commit and its README/configuration before using those features. Update this compatibility record and the example fixtures together when adopting a newer contract.

The included config uses placeholders for local paths and worker settings. It is a starting point, not a portable installer or a security boundary. Worktree isolation does not restrict operating-system permissions.
