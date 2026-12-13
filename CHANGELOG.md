# OrchTrail changelog

## [v0.2.0](https://github.com/DicSeek/OrchTrail/releases/tag/v0.2.0) · environment doctor; field acceptance pending

- Added the read-only `python tools/doctor.py` command to distinguish offline demo requirements from live setup and report local runtime, Git, repository, check-name, writer and required reviewer configuration status.
- Added bilingual live-setup guidance and templates for recording a real task and first-time user trial. Those external acceptance activities remain unverified.
- Extended diagnosis to check the configured repository target ref and required independent reviewer settings.
- See the [implementation status record](docs/decisions/2026-12-13-v011-v020-progress.md) for verification details and current blockers.

## v0.1.1 · MIT license and source scope

- Added a source-by-source permissions audit, including the documented text overlap between the runtime configuration example and the pinned OrchRuntime GPL-3.0-only example.
- Added the MIT `LICENSE`, third-party notices, and bilingual links. Rewrote the runtime config example to reduce overlap with the pinned GPL-3.0-only upstream example; the prior example remains in the published v0.1.0 history.

## [v0.1.0](https://github.com/DicSeek/OrchTrail/releases/tag/v0.1.0) · 2026-12-13

- Added `python demo.py` for five offline scenarios covering approval, unavailable review, repair, scope violations and recovery by task ID.
- Added English and Chinese entry points with separate instructions for the simulation and real tasks on OrchRuntime `f1ebab7`.
- Extended validation to Windows and Ubuntu, including repeatable demo output, the test suite and the standalone fixture report.
- Updated both JSON Schema `$id` URLs to use `DicSeek/OrchTrail`. Consumers that register schemas by ID should update their mappings. Validation rules are unchanged.

See the [release notes](docs/release-v0.1.0.md) for examples and limitations.
