# Phase 3 closeout decisions — 2026-12-11

This is a public, environment-neutral summary of the personal workflow review. It records decisions and planned work; it does not assert that the remaining tasks have shipped.

## Decisions

| Topic | Decision | Reason and boundary |
| --- | --- | --- |
| Task entry point | Route long Git tasks through OrchRuntime. Retire the routine direct-worker polling path. | A durable task ID, background execution, and compact receipt reduce duplicated dispatch and manual polling. A non-Git task needs a deliberate repository baseline before it can use Git worktree isolation. |
| Reasoning effort | Use a moderate default for reconnaissance, review, build, and test tasks; use a stronger default for fixes; reserve the highest setting for explicit escalation. | The 73-event sample suggests the moderate tier is viable, but task assignment is not randomized. Treat this as a policy to measure, not a causal benchmark. |
| Retry and failure accounting | Keep code-quality failures separate from exhausted execution infrastructure. Add structured reason detail before attempting more automation. | Failure categories need to be observable before the workflow can choose reliable automatic remedies. |
| MergeTX | Use symbol-diff output as a risk signal only. Keep the existing Git integration mechanism and path-conflict serialization. | The recorded workload shows few concurrent writes; replacing the merge path would add complexity without measured need. |
| Review | Require a read-only independent review for high-risk changes. If the review channel cannot run, report that state as unavailable. | A missing review is not evidence of approval. |
| Primary branch | Do not automatically push or advance the primary branch. A future promotion command may perform local release checks and a guarded fast-forward after explicit invocation. | Keep release intent visible and recoverable. |
| New components | Defer new services and standalone tools until a measured trigger justifies them. | Prefer adding narrowly scoped capabilities to existing components. |

## Planned implementation sequence

### First: close configuration gaps

- Adopt the task-kind effort policy in local routing guidance and later make the default configurable in OrchRuntime.
- Standardize configured repository checks behind one named interface where the checker supports the needed checks.
- Confirm the direct-worker route has been removed from the active local client configuration. This is a local machine setting and is not part of the public repository configuration.

### Next: improve control-plane evidence

1. Add structured reason categories and redacted summaries to task receipts and ledger reporting.
2. Add `effort_by_kind` configuration with precedence: explicit brief value, task-kind default, then global default.
3. Add a public API change risk signal. A positive, opaque, or unavailable signal must block automatic merge and require review.
4. Prefer the configured independent reviewer for second review. A fallback must use a fresh read-only session and be visible in the receipt; unavailable review remains blocked.
5. Track query, cursor, timeout-budget, and output-integrity fixes in the upstream runtime; its 2026-12-11 review record reports these fixes as implemented.
6. Consider a guarded `promote` command only after the failure taxonomy and integration evidence are established. It must run release checks and refuse diverged branches.

### Finally: add only data-triggered capabilities

- Consider a brief preflight command if ambiguous, invalid, or out-of-scope tasks form a substantial share of newly classified failures.
- Consider a compact repository map only if measurements show cold-start context remains a major fraction of elapsed time and a controlled comparison demonstrates a useful reduction.
- Do not add a long-running index, vector store, or benchmark service without evidence that a simpler script cannot answer the question.

## Acceptance principles

- Any new outcome field must have a documented definition and stable serialization.
- A blocked or unavailable gate must never be interpreted as a pass.
- Automatic integration must remain limited by file count, diff size, allowed paths, configured checks, review policy, and a compare-and-swap update of the integration ref.
- Release promotion must be explicit and fast-forward-only.
- Evaluate changes on new, classified tasks; do not compare unlike task cohorts as if they were randomized experiments.
