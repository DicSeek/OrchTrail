# Metrics and measurement notes

## Personal baseline

Snapshot date: 2026-12-11. The local ledger contained 73 task records from one developer's Windows-first workflow. The aggregate below is included as a case study; the raw event file and task-level details are not published.

| Measure | Snapshot | Notes |
| --- | ---: | --- |
| `ready` outcomes | 41 / 73 (56%) | `ready` means the runtime reached its ready state; it does not mean the work was merged or released. |
| `needs_brain` outcomes | 21 / 73 (29%) | The then-current ledger did not expose enough normalized detail to explain most of these cases. |
| `infra_exhausted` outcomes | 7 / 73 (10%) | All observed in fix tasks in this sample; this is too small to generalize. |
| Sol usage coverage | 56 / 66 (85%) | The denominator is Sol attempts with usage expected; it differs from the 73 task-record count. |
| Sol input tokens per task, mean | 1.56M | Cached input was approximately 1.40M; provider accounting and workload affect this value. |
| Sol elapsed time, p50 / p90 | 600s / 1,203s | End-to-end ledger timing for the observed cohort. |
| Moderate effort: ready / p50 | 13 / 19 (68%) / 523s | Task selection was not randomized. Do not infer that effort alone caused the outcome. |
| High effort: ready / p50 | 26 / 44 (59%) / 674s | Task selection was not randomized. Do not infer that effort alone caused the outcome. |

The displayed terminal categories are selected measures, not a complete partition of all 73 records. Rounded percentages may not sum exactly. Repository-level counts, task IDs, prompts, source paths, worker transcripts, provider identifiers, and raw cost records are omitted.

## Targets for the next review

These are working thresholds for this personal workflow, not guarantees:

| Measure | Next review threshold |
| --- | ---: |
| `ready` rate across a comparable cohort | at least 75% provisional |
| `needs_brain` | at most 15%, with every such outcome carrying a reason category |
| `infra_exhausted` | at most 5% |
| Sol usage coverage | at least 95% |
| Mean Sol input tokens | at most 1.1M after any repository-map change |
| Sol p50 elapsed time | at most 450s |
| Planner turns per task | at most 2.0 |
| Public API changes automatically integrated without review | 0 |

The earlier 80% goal refers to a write-task first-pass closure rate. It is not the same measure as the 75% `ready` rate above. Keep those metrics separate and define the task cohort before comparing them.

## Measurement rules

- Preserve the denominator, cohort window, and definition with every percentage.
- Separate tasks from worker attempts. Token coverage is measured over attempts; ready rate is measured over task records.
- Report sample sizes next to percentages and percentiles. Small cohorts can move sharply after one outcome.
- Compare task kinds and risk classes separately where possible. Routing policy changes the work assigned to each worker and effort tier.
- Treat latency and token movement as observations, not quality measures by themselves.
- Freeze baseline commits and briefs before a controlled comparison. Keep the comparison small and reversible.
- Publish only reviewed aggregates. Keep raw ledgers, prompts, source diffs, logs, local paths, and credential-bearing configuration private.