"""Local file checks and simulated decisions for the five OrchTrail examples."""

import hashlib
import json
import shutil
from fnmatch import fnmatchcase
from pathlib import Path

from tools.workflow_report import read_json_lines


def append_record(path: Path, record: dict) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, sort_keys=True) + "\n")


def collect(path: Path, task_id: str) -> dict:
    matches = [record for _, record in read_json_lines(path) if record["id"] == task_id]
    if len(matches) != 1:
        raise ValueError(f"Expected one receipt for {task_id}, found {len(matches)}")
    return matches[0]


def snapshot(folder: Path) -> dict[str, str]:
    return {
        path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in folder.rglob("*") if path.is_file()
    }


def fingerprint(record: dict) -> str:
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()[:40]


def outside_scope(brief: dict, base: dict, candidate: dict) -> list[str]:
    changed = {path for path in base.keys() | candidate.keys() if base.get(path) != candidate.get(path)}
    return sorted(
        path for path in changed
        if not any(fnmatchcase(path, pattern) for pattern in brief["allowed_globs"])
        or any(fnmatchcase(path, pattern) for pattern in brief["forbidden_paths"])
    )


def check_readme(folder: Path) -> dict[str, str]:
    readme = folder / "README.md"
    lines = readme.read_text(encoding="utf-8").splitlines() if readme.is_file() else []
    section = lines[lines.index("## Install") + 1:] if "## Install" in lines else []
    return {
        "build_command": "pass" if "`cargo build`" in section else "fail",
        "test_command": "pass" if "`cargo test`" in section else "fail",
    }


def simulated_edit(folder: Path, *, omit_test: bool = False, extra_file: bool = False) -> None:
    readme = folder / "README.md"
    title = readme.read_text(encoding="utf-8").splitlines()[0]
    content = f"{title}\n\n## Install\n\n`cargo build`\n"
    if not omit_test:
        content += "`cargo test`\n"
    readme.write_text(content, encoding="utf-8", newline="\n")
    if extra_file:
        (folder / "src/lib.rs").write_bytes(b"pub fn unexpected() {}\n")


def simulated_review(brief: dict, oid: str) -> dict:
    if brief["second_review"] == "off":
        return {"status": "not_required", "candidate_oid": oid}
    return {"status": "inconclusive", "candidate_oid": oid, "trigger": brief["second_review"], "worker": "hydrogen"}


def checks_passed(brief: dict, checks: dict) -> bool:
    return bool(checks) and checks == dict.fromkeys(brief["checks"], "pass")


def blocking_reason(brief: dict, checks: dict, violations: list[str], oid: str, review: dict) -> str | None:
    if violations:
        return "out_of_scope"
    if not checks_passed(brief, checks):
        return "checks_failed"
    if review.get("candidate_oid") != oid:
        return "review_candidate_mismatch"
    if brief["second_review"] != "off" and review.get("status") != "approved":
        return "second_review_unavailable"
    return None


def execute(root: Path, brief: dict, *, omit_test: bool = False, extra_file: bool = False) -> dict:
    task_id = brief["request_id"]
    folder = root / task_id
    baseline = root / "baseline" / task_id
    (baseline / "src").mkdir(parents=True)
    (baseline / "src/lib.rs").write_bytes(b"pub fn sample() {}\n")
    (baseline / "README.md").write_bytes(f"# Sample {task_id}\n".encode())
    base = snapshot(baseline)
    shutil.copytree(baseline, folder)
    append_record(root / "briefs.jsonl", brief)

    attempts = []
    for attempt in range(2):
        simulated_edit(folder, omit_test=omit_test and attempt == 0, extra_file=extra_file)
        checks = check_readme(folder)
        attempts.append(checks)
        candidate = snapshot(folder)
        violations = outside_scope(brief, base, candidate)
        if violations or checks_passed(brief, checks):
            break

    oid = fingerprint(candidate)
    if snapshot(baseline) != base:
        raise ValueError(f"{task_id}: baseline changed")
    review = simulated_review(brief, oid)
    reason = blocking_reason(brief, checks, violations, oid, review)
    receipt = {
        "schema_version": 1, "id": task_id, "candidate_oid": oid,
        "execution_state": "needs_brain" if reason else "ready", "finalize_state": "pending",
        "reason_code": reason or "checks_passed", "second_review": review,
        "acceptance": "pass" if checks_passed(brief, checks) else "fail",
        "worker": review.get("worker", "sol"), "decision_token": "<redacted>",
        "quality_repairs": len(attempts) - 1, "attempts": attempts, "checks": checks,
        "out_of_scope": violations,
    }
    append_record(root / "receipts.jsonl", receipt)
    append_record(root / "events.jsonl", {
        "task_id": task_id, "repo_id": brief["repo_id"], "kind": brief["kind"],
        "worker": "sol", "effort": None, "duration_ms": 0,
        "usage": dict.fromkeys(("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_tokens")),
        "outcome": receipt["execution_state"], "checks": checks,
    })
    return receipt


def approve(root: Path, brief: dict, receipt: dict) -> None:
    task_id = brief["request_id"]
    candidate = snapshot(root / task_id)
    candidate_oid = fingerprint(candidate)
    if receipt["id"] != task_id or receipt["candidate_oid"] != candidate_oid:
        raise ValueError(f"{task_id}: candidate changed after checks")
    violations = outside_scope(brief, snapshot(root / "baseline" / task_id), candidate)
    reason = blocking_reason(brief, receipt["checks"], violations, candidate_oid, receipt["second_review"])
    if reason or receipt["execution_state"] != "ready" or receipt["finalize_state"] != "pending":
        raise ValueError(f"{task_id}: {reason or 'not pending approval'}")
    path = root / "integrations.jsonl"
    if path.exists() and any(record["task_id"] == task_id for _, record in read_json_lines(path)):
        raise ValueError(f"{task_id}: already integrated")
    append_record(path, {"task_id": task_id, "candidate_oid": candidate_oid, "decision": "approved"})
