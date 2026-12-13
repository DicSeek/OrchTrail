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
| Sol recorded execution + validation duration, p50 / p90 | 600s / 1,203s | Ledger activity duration only. It excludes queue wait, human review, integration, and release; it is not end-to-end wall-clock time. |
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
| Sol p50 recorded execution + validation duration | at most 450s |
| Planner turns per task | at most 2.0 |
| Public API changes automatically integrated without review | 0 |

The earlier 80% goal refers to a write-task first-pass closure rate. It is not the same measure as the 75% `ready` rate above. Keep those metrics separate and define the task cohort before comparing them.

## Delivery and intervention metrics

The terminal-event format does not record owner acceptance, integration, release, post-integration regression, rollback, or hands-on human time. Do not infer these outcomes from `ready`. Use `examples/delivery-log.example.csv` as an optional local annotation keyed by `requirement_id`; keep the completed file private. Add one row per real requirement after its outcome is known, not one row per attempt or subtask.

| Measure | Definition | Source |
| --- | --- | --- |
| `ready` share | Ready terminal tasks / all terminal tasks in the stated cohort | JSONL events |
| Write-task first-pass closure | Write tasks ready after the first execution and validation attempt / write tasks in the cohort | Attempt-level ledger and task access; not derivable from v1 terminal events alone |
| Acceptance rate | Accepted requirements / annotated requirements | Local delivery log |
| Release rate | Released accepted requirements / accepted requirements | Local delivery log |
| Regression / rollback rate | Requirements with regression or rollback / released requirements with known status | Local delivery log |
| Human intervention | Hands-on minutes per accepted requirement; report annotation coverage alongside it | Local delivery log |
| Time saved | Matched manual baseline minutes minus hands-on minutes; compare only similar requirements | Local delivery log |

Record `accepted` and `released` as `true` or `false` at a defined cutoff. Include rejected requirements. Update the existing row when an accepted requirement ships. Leave `regression` and `rolled_back` blank until the agreed follow-up window closes or an incident is known. Each has its own coverage denominator. Leave unknown time fields blank. Savings cover only accepted requirements with paired measurements and exclude time spent on rejected work. Use this figure for like-for-like comparisons.

## Reading the local report

The report takes the entire input file as one cohort. Use a consistent time window across files. The CSV is a separate requirement-level summary with no inferred task-to-requirement mapping. Hands-on time is reported both for all annotated requirements, including rejected work, and accepted requirements. Savings are only calculated for accepted requirements with paired measurements.

- Duration percentiles use nearest rank, taking item `ceil(p × n)` in ascending order. Recorded zero durations count, including canceled tasks. Sol percentiles use the subset with `worker` equal to `sol`.
- Sol input coverage counts Sol tasks with recorded `input_tokens` divided by Sol tasks. The historical 56/66 figure counts attempts. One task can aggregate several attempts and include partial token data.
- Reason coverage counts `needs_brain`, `infra_exhausted`, `timed_out` and `failed` tasks with a reason code over all such tasks. The pinned event exporter omits reasons. Supply `--receipts` for a matching subset of terminal tasks. Duplicate IDs, conflicting outcomes and unmatched receipts cause an error. Missing reasons remain unknown.

## Measurement rules

- Preserve the denominator, cohort window, and definition with every percentage.
- Keep task-level and attempt-level coverage separate. Compare rates only when the units match.
- Report sample sizes next to percentages and percentiles. Small cohorts can move sharply after one outcome.
- Compare task kinds and risk classes separately where possible. Routing policy changes the work assigned to each worker and effort tier.
- Treat latency and token movement as observations, not quality measures by themselves.
- Freeze baseline commits and briefs before a controlled comparison. Keep the comparison small and reversible.
- Report merge, release, regression, rollback, and human-time metrics separately from runtime execution outcomes.
- Publish only reviewed aggregates. Keep raw ledgers, prompts, source diffs, logs, local paths, and credential-bearing configuration private.
