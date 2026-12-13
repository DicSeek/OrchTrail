# OrchTrail v0.1.0 · draft release notes

**Unreleased.** Run `python demo.py` from the repository root with Python 3.11+. The offline demo uses standard-library file checks and the local report. Worker responses, reviewer availability, owner decisions and branch updates are simulated. Recovery reloads local demo state only. Real dispatch requires [OrchRuntime `f1ebab7`](compatibility.md) and [configured workers](quickstart.md).

## Candidate evidence

Copy this record into the release description for the exact tested commit. Attach the [Actions run](https://github.com/DicSeek/personal-ai-workflow/actions/workflows/validate-examples.yml) URL and use its job summaries and logs. Record only synthetic output and reviewed aggregates.

| Clean checkout | Commit and run URL | Python and first run time | Test counts and report result |
| --- | --- | --- | --- |
| Ubuntu | Pending | Pending | Pending |
| Windows | Pending | Pending | Pending |

## Local rehearsal · 2026-12-13

An isolated Windows copy of the working files based on `9262612` excluded `.git`, local dependencies and ignored files. Two runs per interpreter produced identical output with no model configuration, no extra files and no changes to the copied files. The standalone sample report also passed. These timings cover the full command and exclude environment setup.

| Python | First run | Second run |
| --- | ---: | ---: |
| 3.11.18 | 0.208 s | 0.192 s |
| 3.12.3 | 0.172 s | 0.148 s |
| 3.13.0 | 0.122 s | 0.120 s |

The demo recorded five tasks, six executions, one repair, one simulated integration and zero releases. The final local suite passed all 28 tests on each of the three Windows interpreters. It covered stale reviews, exhausted repairs, duplicate accounting and bilingual command consistency. The offline test also runs twice with site packages disabled and rejects Python socket and subprocess calls.

An independent AI reader used the first screen of the Chinese README on Windows and ran the command in 0.208 seconds on the working copy based on `9262612`. It identified 001, 003 and 005 as eligible for evaluation, the missing review on 002 and the scope violation on 004. It recognized that only 001 was integrated in the simulation and that release was still pending. The reader understood retrieval by ID but could not see a live recovery command. It also found the timing of `pending` unclear. The demo now labels receipts before approval and shows the live `orch wait` command. The human trial and clean release checkout remain pending.

## Independent first use / 独立首次试用

Ask a person uninvolved in development to start with Python and the checkout ready. Give them the command without hints. Time from entering it to seeing both decisions and the reasons. The target is under one minute. Record their explanation before discussing the expected results.

请未参与开发的人在备好 Python 和仓库后独立运行 `python demo.py`。从输入命令开始计时，到看到两项不同的决定及依据为止。先记录原话，再核对答案。

| Observation / 观察项 | Result / 记录 |
| --- | --- |
| Date, commit, OS and Python / 日期、提交、系统与 Python | Pending |
| Elapsed seconds and any hints / 耗时与提示 | Pending |
| Which change can be considered for integration and why? / 哪项能进入合并评估？依据是什么？ | Pending |
| Which change must wait and why? / 哪项要暂停？原因是什么？ | Pending |
| How would you retrieve the original result? / 怎样取回原任务的结果？ | Pending |
| Friction, fixes and retest / 卡点、修复与复测 | Pending |

## Before tagging

- [ ] Record both platforms and test totals for the same commit. Verify two identical offline runs with networking disabled, no model configuration, no leftover temporary data and a clean checkout.
- [ ] Save the five outcomes. Confirm pending approval before simulated integration, missing review blocking integration, one repair with one terminal event, rejected out-of-scope changes and recovery with no duplicate task. Verify stale review and exhausted retries remain blocked.
- [ ] Complete the independent trial and resolve any obstacles. Check both homepages, commands, links and public data for accuracy and privacy.
- [ ] Confirm [sources, scope and attribution](../CONTRIBUTING.md#sources-and-permissions) with the maintainer before adding a license. Synchronize both homepages, contribution and security notes.
- [ ] Tag `v0.1.0` only at the verified commit once these checks pass. Revalidate any changes to the candidate.
