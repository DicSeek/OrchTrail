# OrchTrail v0.1.0

[GitHub Release and CI results](https://github.com/DicSeek/OrchTrail/releases/tag/v0.1.0) · [English guide](../README.md) · [中文指南](../README.zh-CN.md)

Two changes pass their checks. Which one can you consider merging? Run the offline demo from the repository root with Python 3.11+ to compare their receipts. It uses only the standard library and needs no network or model account.

```sh
python demo.py
```

## Reading the five receipts

| Task | What to look for |
| --- | --- |
| 001 | `ready` leaves approval pending. Only this task receives simulated approval and integration. |
| 002 | Checks pass, but required review is unavailable. Keep the change on hold until the exact candidate is reviewed. |
| 003 | A repair adds an execution. The report still counts one task and one terminal event. |
| 004 | An edit outside the approved scope blocks integration. The baseline stays intact. |
| 005 | The original task ID retrieves the receipt from disk without a second dispatch. |

File checks and reporting run locally. The demo simulates worker responses, review availability, owner decisions and branch updates. For live tasks, configure [OrchRuntime `f1ebab7`](compatibility.md) and [local workers](quickstart.md).

## Upgrading from the release candidate

The existing repository moved to [DicSeek/OrchTrail](https://github.com/DicSeek/OrchTrail). If you register JSON schemas by `$id`, update the URLs for the [task brief](../schemas/task-brief-v1.schema.json) and [terminal event](../schemas/terminal-event-v1.schema.json). The validation rules are unchanged.

## Verification and feedback

The [validation workflow](../.github/workflows/validate-examples.yml) runs the test suite, compares two demo runs and checks the sample report on Windows and Ubuntu with Python 3.11 and 3.12.

Independent first-time user feedback is still pending. If you try the demo, tell us which receipt made you pause and why. Use [synthetic examples only](../SECURITY.md). The repository has no declared license. See [sources and permissions](../CONTRIBUTING.md#sources-and-permissions).
