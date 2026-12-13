# OrchTrail v0.2.0 · Environment Doctor

OrchTrail v0.2.0 adds a read-only local diagnostic for checking prerequisites before preparing a live task. The offline demo remains available without OrchRuntime or a private configuration.

## What's new

- Run `python tools/doctor.py` to check Python, Git, local OrchRuntime version reporting, repository registration and target ref, named checks, writer configuration and any required reviewer configuration.
- Get remediation guidance for missing runtime/configuration, unregistered repositories, mismatched check names, missing writer or reviewer settings, and incomplete repository registration.
- Follow bilingual quickstarts and use sanitized examples/templates to record field evidence.
- The configuration sample is independently rewritten for the documented OrchRuntime contract. The project now declares MIT for OrchTrail-authored materials; see [`LICENSE`](../LICENSE), [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md), and the [permissions audit](permissions-audit.md).

## Verification and limits

- The full local suite passes: 39 tests with Python 3.13 and `jsonschema==4.23.0`.
- The offline demo runs twice with identical output. The diagnostic was checked on a Windows environment without OrchRuntime or a local config; expected live setup checks fail while offline requirements pass.
- This release does not claim a successful real OrchRuntime task or disconnect recovery. No live task receipt/candidate was available for verification.
- An independent first-time user trial was not conducted. Its usability observations and retest remain outstanding.
- The diagnostic only reads a local runtime's `--version` response; it does not verify the executable commit against the documented compatibility pin. Verify that pin manually before dispatch.
- The v0.1.0 Git history contains an earlier configuration example with text overlap against the pinned GPL-3.0-only OrchRuntime example. The current sample replaces it, and [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md) records this history.

For setup instructions, see [English](quickstart.md) and [简体中文](quickstart.zh-CN.md). See the [implementation and validation record](decisions/2026-12-13-v011-v020-progress.md) for details.
