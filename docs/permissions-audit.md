# OrchTrail Source and Permissions Audit

Audit date: 2026-12-13. The maintainer has selected MIT for original OrchTrail
material, as recorded in the root [`LICENSE`](../LICENSE). At the pre-release
baseline `df6b31f`, Git history records DicSeek as the author of five commits;
commit metadata does not independently establish rights ownership. Third-party
projects, quoted material, and content expressly excluded below retain their
own terms.

| Material | Observed origin | Potential rights holder / terms | Current treatment |
| --- | --- | --- | --- |
| `demo.py`, `tools/*.py`, `tests/*.py` | Original project history; Git currently records DicSeek as author | MIT selected by the maintainer for project-authored material | Include original project-authored code in MIT scope under [`LICENSE`](../LICENSE). |
| Root Markdown files and `docs/**/*.md` | Original project history, except portions that quote or describe external interfaces | MIT selected for original prose; linked projects and quotations retain their own rights | Include original prose. Do not imply MIT relicenses external projects, quoted material, or private source data. |
| `templates/**`, `docs/workflow-overview.svg` | Added in project history; SVG uses local shapes and system font names, with no font files embedded | No separate asset source is recorded; MIT selected for original material | Include project-authored template and artwork. |
| `schemas/**`, `examples/task-brief.example.json`, `examples/events.sample.jsonl`, `examples/receipts.sample.jsonl`, `examples/delivery-log.example.csv` | Created in this repository to document/test the OrchRuntime v1 contract; schemas and fixtures use externally defined field names | MIT selected for original descriptions and synthetic fixture expression; interface names/contract remain attributable to OrchRuntime | Include original files with compatibility attribution. No upstream license is granted by OrchTrail. Recheck if any prose or fixture is copied from upstream. |
| `examples/orch.example.toml` | Initially added in `b9d140c`; rewritten here on 2026-12-13 using the documented contract. Earlier version shared extensive structure and values with upstream `orch.example.toml` at [`f1ebab7`](https://github.com/DicSeek/orch-runtime/tree/f1ebab7b1156a22ad4b111db5ead216a3db0a114). OrchRuntime declares `GPL-3.0-only`. | Runtime field names and required structure remain tied to the external interface. | The current version removes upstream explanatory comments and most matching values/commands. It is licensed as OrchTrail-authored example material under MIT, with compatibility attribution in [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md). The earlier overlapping version is present in the already-published v0.1.0 history; this repository does not make a legal determination about that historical overlap. |
| `docs/metrics.md` | Aggregate figures compiled from a private personal ledger | The repository contains reviewed aggregate figures, not the source ledger | MIT covers the published project-authored explanation and aggregate presentation. Keep the raw ledger private and outside the repository. |
| External projects, CI actions, badges, hosted services and Python test dependency | Linked or invoked by project files; maintained externally | Their respective terms apply. The pinned OrchRuntime source declares `GPL-3.0-only`. | Excluded from project-wide MIT scope. Preserve applicable attributions and licenses. |

## Scope notes

- The v0.1.0 Git history contains the earlier configuration example with text overlap against the pinned GPL-3.0-only source. The current example replaces that content for future releases; this repository does not make a legal determination about the historical overlap.
- Keep the raw metrics ledger private and outside the repository. Only the reviewed aggregate figures are included.
- Preserve compatibility attribution for OrchRuntime. Its software and documentation retain their own license; the project MIT grant does not cover them.

The MIT license applies to OrchTrail-authored material in the current repository.
Third-party projects and excluded material retain their own terms. This audit
records the selected scope and observed sources, not a legal determination.
