# Architecture and implementation status

This is the target operating model for a single-developer AI coding workflow. It builds on OrchRuntime and keeps provider-specific details behind worker configuration.

```mermaid
flowchart TD
    P[Planner / human] -->|brief and constraints| O[OrchRuntime control plane]
    O --> Q[Queue, deadlines, task state]
    Q --> W[Writer worker in isolated Git worktree]
    W --> C[Deterministic checks and scope review]
    C -->|low risk and all gates pass| I[Integration branch]
    C -->|review required| R[Independent read-only reviewer]
    R --> H[Human merge or discard decision]
    H --> I
    I -->|explicit promotion after release checks| M[Primary branch]
    O --> L[Ledger and compact evidence]
```

## Responsibilities

| Layer | Responsibility | Boundary |
| --- | --- | --- |
| Planner | Define the objective, context, allowed paths, checks, and acceptance conditions; decide ambiguous or high-impact outcomes. | Does not poll long tasks or act as the worker's build debugger. |
| Control plane | Queue work, persist state, manage deadlines and retries, create worktrees, collect evidence, and serialize conflicting writes. | Does not make product or merge decisions on behalf of the owner. |
| Worker | Implement a bounded task in its assigned worktree. A separate read-only worker can inspect a frozen candidate. | Does not own retries, acceptance policy, or the task ledger. |
| Deterministic gates | Check changed paths, run configured tests and formatters, and record machine-readable outcomes. | A passing check is evidence, not approval to publish. |
| Integration and promotion | Collect approved work on an integration ref; run release checks before a person explicitly advances the primary branch. | No background process pushes the primary branch. |

## Operating flow

1. The planner submits a bounded task through `orch run` or the MCP interface. Long-running work has one durable task ID and can be collected after a client disconnect.
2. OrchRuntime creates or selects an isolated Git worktree, applies the task's path policy, and starts an allowed worker.
3. The runtime runs the repository's configured checks and records the candidate and its evidence. Failed checks can use the configured repair limit; infrastructure failure remains distinct from a code-review decision.
4. Low-risk automatic integration is permitted only when the repository policy allows it and all deterministic thresholds pass. Higher-risk changes or required reviews return evidence for a human decision.
5. A separate release step validates the integration ref. Promotion to the primary branch is explicit and requires a fast-forwardable state.

## What exists today

The [pinned runtime](compatibility.md) implements `orch run` and `orch wait --collect`, Git worktree isolation, configured checks, task and usage accounting, event export, bounded repair attempts, optional second review, low-risk automatic merge to an integration ref, and controlled task finalization. See the upstream [OrchRuntime README](https://github.com/DicSeek/orch-runtime/blob/f1ebab7b1156a22ad4b111db5ead216a3db0a114/README.md) and [example configuration](https://github.com/DicSeek/orch-runtime/blob/f1ebab7b1156a22ad4b111db5ead216a3db0a114/orch.example.toml).

At this commit `key_only` uses paths, file count and net line changes. A small signature change in an ordinary module can escape these checks. For public interfaces, migrations or uncertain impact, use `second_review` set to `always`, omit `auto_merge` and review the frozen diff manually. The [release runbook](manual-release.md) covers the remaining steps.

This workflow description does not change those runtime contracts. It provides the surrounding operating model and records future proposals separately.

## Planned capabilities

These items are proposals from the 2026-12-11 review and are not represented as shipped runtime behavior here:

- Normalize failure reasons into a stable taxonomy and add a short, redacted reason summary for non-ready outcomes.
- Resolve a default reasoning effort from task kind when a brief omits it, while preserving explicit per-task overrides.
- Use a syntax-aware public API change signal to require review and block automatic integration when the signal is positive or unavailable.
- Prefer an independent reviewer channel and record explicit fallback or unavailable states.
- Add an explicit release-promotion command that runs release checks and only fast-forwards the primary branch.
- Add brief preflight validation and a small repository map only if future ledger data shows they address recurring failures or cold-start cost.

External tools such as a policy checker or symbol-diff utility remain optional integrations. They are not prerequisites for using OrchRuntime and are not part of the control plane's source of truth.

## Safety and trust boundaries

- The executor runs with the local user's operating-system permissions. A Git worktree is workspace isolation; it is not a security sandbox.
- Only configured worker/provider/model combinations should be allowed. Credentials belong in environment variables or a secret store, never in task briefs or committed configuration.
- Review evidence must be tied to the exact candidate commit that will be integrated.
- Missing or unavailable checks and reviewers must be reported as unavailable or blocked; they must not be silently treated as a pass.
- Integration may be automated only under explicit, measurable policy. Promotion to the primary branch remains an intentional action.
- Raw ledgers and worker output can contain private source context. Keep operational records local unless they have been reviewed and redacted for publication.
