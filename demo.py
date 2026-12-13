"""Run OrchTrail's self-checking, offline delivery walkthrough."""

import csv
import json
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from tools import workflow_report
from tools.simulation import approve, collect, execute, fingerprint, snapshot


EXAMPLES = Path(__file__).resolve().parent / "examples"
TASKS = [f"example-task-{number:03}" for number in range(1, 6)]


def make_brief(task_id: str, *, require_review: bool = False) -> dict:
    template = json.loads((EXAMPLES / "task-brief.example.json").read_text(encoding="utf-8"))
    return template | {
        "request_id": task_id, "repo_id": "offline-sample", "context_files": ["README.md"],
        "checks": ["build_command", "test_command"], "second_review": "always" if require_review else "off",
    }


def dispatch(root: Path) -> str:
    first = make_brief(TASKS[0])
    receipt = execute(root, first)
    execute(root, make_brief(TASKS[1], require_review=True))
    if (root / "integrations.jsonl").exists():
        raise ValueError("Integration before approval")
    approve(root, first, receipt)
    with (root / "delivery.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["requirement_id", "accepted", "released", "regression", "rolled_back",
                         "human_minutes", "baseline_minutes"])
        writer.writerow(["install-docs", "true", "false", "", "", "", ""])

    execute(root, make_brief(TASKS[2]), omit_test=True)
    execute(root, make_brief(TASKS[3]), extra_file=True)
    last = execute(root, make_brief(TASKS[4]))
    (root / "last-task.txt").write_text(last["id"], encoding="utf-8")
    return fingerprint(last)


def verify(root: Path, receipts: list[dict], events: list[dict]) -> None:
    briefs = [record for _, record in workflow_report.read_json_lines(root / "briefs.jsonl")]
    integrations = [record for _, record in workflow_report.read_json_lines(root / "integrations.jsonl")]
    expected = [
        ("ready", "checks_passed", "not_required", []),
        ("needs_brain", "second_review_unavailable", "inconclusive", []),
        ("ready", "checks_passed", "not_required", []),
        ("needs_brain", "out_of_scope", "not_required", ["src/lib.rs"]),
        ("ready", "checks_passed", "not_required", []),
    ]
    passed = {"build_command": "pass", "test_command": "pass"}
    for task_id, brief, event, receipt, result in zip(TASKS, briefs, events, receipts, expected, strict=True):
        if not task_id == brief["request_id"] == event["task_id"] == receipt["id"]:
            raise ValueError(f"Missing or duplicate evidence for {task_id}")
        review = receipt["second_review"]
        actual = (event["outcome"], event["reason_code"], review["status"], receipt["out_of_scope"])
        if actual != result or receipt["finalize_state"] != "pending":
            raise ValueError(f"Unexpected decision for {task_id}: {actual}")
        if not review["candidate_oid"] == receipt["candidate_oid"] == fingerprint(snapshot(root / task_id)):
            raise ValueError(f"Stale review for {task_id}")
        attempts = [passed | {"test_command": "fail"}, passed] if task_id == TASKS[2] else [passed]
        if receipt["attempts"] != attempts or receipt["quality_repairs"] != len(attempts) - 1:
            raise ValueError(f"Unexpected execution count or check results for {task_id}")
        if set(brief["checks"]) != passed.keys() or receipt["acceptance"] != "pass":
            raise ValueError(f"Unexpected acceptance for {task_id}")
        if receipt["checks"] != passed or event["checks"] != passed:
            raise ValueError(f"Inconsistent checks for {task_id}")
    if integrations != [{"task_id": TASKS[0], "candidate_oid": receipts[0]["candidate_oid"], "decision": "approved"}]:
        raise ValueError("Unexpected integration record")


def run_demo(root: Path) -> str:
    previous = dispatch(root)
    saved_id = (root / "last-task.txt").read_text(encoding="utf-8")
    recovered = collect(root / "receipts.jsonl", saved_id)
    if saved_id != TASKS[4] or fingerprint(recovered) != previous:
        raise ValueError("Recovered receipt differs from the original")

    receipts = [record for _, record in workflow_report.read_json_lines(root / "receipts.jsonl")]
    events = workflow_report.read_events(root / "events.jsonl")
    workflow_report.attach_reasons(events, root / "receipts.jsonl")
    verify(root, receipts, events)
    delivery = workflow_report.read_delivery_log(root / "delivery.csv")
    if len(delivery) != 1 or delivery[0]["accepted"] != "true" or delivery[0]["released"] != "false":
        raise ValueError("Expected one accepted, unreleased requirement")

    lines = [
        "Real: local README checks and report. Simulated: writer, review, approval and integration.",
        "", "Receipts before approval (candidate IDs are local file fingerprints)",
        "Task              Checks  Review          Outcome      Decision  Candidate",
    ]
    for receipt in receipts:
        lines.append(
            f"{receipt['id']:<18}{receipt['acceptance']:<8}{receipt['second_review']['status']:<16}"
            f"{receipt['execution_state']:<13}{receipt['finalize_state']:<10}{receipt['candidate_oid'][:12]}"
        )
    lines.extend([
        "", "001  Inspect README.md before approval. Added `cargo build` and `cargo test`.",
        f"002  Stop integration. Required review missing: {receipts[1]['reason_code']}",
        "001  After simulated approval: integrated. Release: no (delivery log).",
        "003  Missing `cargo test` -> repaired. Checks: fail -> pass, one terminal event.",
        f"004  Blocked outside scope: {', '.join(receipts[3]['out_of_scope'])}. Baseline unchanged.",
        f"005  Reopened {saved_id} from disk. Same receipt, no resubmission or rerun.",
        "     Live tasks only: orch wait <original-task-id> --config <path> --collect",
        "", f"Executions: {sum(len(item['attempts']) for item in receipts)}  "
        f"Repairs: {sum(item['quality_repairs'] for item in receipts)}  Simulated integrations: 1",
        "Synthetic cohort only. Durations are placeholders, token usage is unknown.",
        "",
        workflow_report.summarize(events, delivery),
    ])
    return "\n".join(lines)


def main() -> int:
    print("OFFLINE SIMULATION    OrchTrail / 05 tasks", flush=True)
    if sys.version_info < (3, 11):
        print("OrchTrail requires Python 3.11 or newer.", file=sys.stderr)
        return 2
    try:
        with tempfile.TemporaryDirectory(prefix="orchtrail-") as directory:
            print(run_demo(Path(directory)), end="")
    except (OSError, ValueError, KeyError, csv.Error) as error:
        print(f"Demo failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
