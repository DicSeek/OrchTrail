#!/usr/bin/env python3
"""Summarize local OrchRuntime events and optional requirement annotations."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Any


def read_json_lines(path: Path):
    with path.open(encoding="utf-8-sig") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {error.msg}") from error
            if not isinstance(record, dict):
                raise ValueError(f"{path}:{line_number}: expected a JSON object")
            yield line_number, record


def read_events(path: Path) -> list[dict[str, Any]]:
    events = []
    task_ids = set()
    for line_number, event in read_json_lines(path):
        task_id = event.get("task_id")
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError(f"{path}:{line_number}: missing task_id")
        if task_id in task_ids:
            raise ValueError(f"{path}:{line_number}: duplicate task_id {task_id}")
        if not isinstance(event.get("usage"), dict):
            raise ValueError(f"{path}:{line_number}: usage must be an object")
        if event.get("outcome") not in (
            "ready", "needs_brain", "infra_exhausted", "failed", "timed_out", "canceled", "skipped"
        ):
            raise ValueError(f"{path}:{line_number}: invalid or missing outcome")
        if "worker" not in event or event["worker"] not in ("sol", "hydrogen", None):
            raise ValueError(f"{path}:{line_number}: invalid worker")
        for field in ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_tokens"):
            if field not in event["usage"]:
                raise ValueError(f"{path}:{line_number}: missing usage.{field}")
            value = event["usage"][field]
            if value is not None and (type(value) is not int or value < 0):
                raise ValueError(f"{path}:{line_number}: usage.{field} must be a non-negative integer or null")
        if type(event.get("duration_ms")) is not int or event["duration_ms"] < 0:
            raise ValueError(f"{path}:{line_number}: duration_ms must be a non-negative integer")
        task_ids.add(task_id)
        events.append(event)
    if not events:
        raise ValueError(f"{path}: no terminal events found")
    return events


def attach_reasons(events: list[dict[str, Any]], path: Path) -> None:
    tasks = {event["task_id"]: event for event in events}
    seen = set()
    for line_number, receipt in read_json_lines(path):
        task_id = receipt.get("id")
        if receipt.get("schema_version") != 1 or not isinstance(task_id, str) or task_id not in tasks:
            raise ValueError(f"{path}:{line_number}: expected a v1 receipt for a task in the event file")
        if task_id in seen:
            raise ValueError(f"{path}:{line_number}: duplicate receipt id")
        seen.add(task_id)
        event = tasks[task_id]
        if receipt.get("execution_state") != event["outcome"]:
            raise ValueError(f"{path}:{line_number}: receipt and event outcomes disagree")
        reason = receipt.get("reason_code")
        if not isinstance(reason, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", reason):
            raise ValueError(f"{path}:{line_number}: expected a short reason_code identifier")
        if event.get("reason_code") and event["reason_code"] != reason:
            raise ValueError(f"{path}:{line_number}: receipt and event reason codes disagree")
        event["reason_code"] = reason


def read_delivery_log(path: Path) -> list[dict[str, Any]]:
    expected = [
        "requirement_id",
        "accepted",
        "released",
        "regression",
        "rolled_back",
        "human_minutes",
        "baseline_minutes",
    ]
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != expected:
            raise ValueError(f"{path}: expected columns {', '.join(expected)}")
        for line_number, row in enumerate(reader, 2):
            if None in row or None in row.values():
                raise ValueError(f"{path}:{line_number}: row does not match header width")
            requirement_id = (row.get("requirement_id") or "").strip()
            if not requirement_id:
                raise ValueError(f"{path}:{line_number}: requirement_id is required")
            if requirement_id in seen:
                raise ValueError(f"{path}:{line_number}: duplicate requirement_id {requirement_id}")
            seen.add(requirement_id)
            row["requirement_id"] = requirement_id
            for name in ("accepted", "released", "regression", "rolled_back"):
                value = (row.get(name) or "").strip().lower()
                if value and value not in {"true", "false"}:
                    raise ValueError(f"{path}:{line_number}: {name} must be true, false, or blank")
                row[name] = value
            if not row["accepted"] or not row["released"]:
                raise ValueError(f"{path}:{line_number}: accepted and released must be true or false")
            if row["released"] == "true" and row["accepted"] != "true":
                raise ValueError(f"{path}:{line_number}: a released requirement must be accepted")
            if row["released"] == "false" and "true" in (row["regression"], row["rolled_back"]):
                raise ValueError(f"{path}:{line_number}: post-release outcomes require a release")
            for name in ("human_minutes", "baseline_minutes"):
                value = (row.get(name) or "").strip()
                if value:
                    try:
                        number = float(value)
                    except ValueError as error:
                        raise ValueError(f"{path}:{line_number}: {name} must be numeric") from error
                    if not math.isfinite(number) or number < 0:
                        raise ValueError(f"{path}:{line_number}: {name} must be finite and non-negative")
                    row[name] = number
                else:
                    row[name] = None
            rows.append(row)
    return rows


def percentage(numerator: int, denominator: int) -> str:
    return "n/a" if denominator == 0 else f"{numerator}/{denominator} ({numerator / denominator:.1%})"


def percentile(values: list[int], quantile: float) -> int | float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max(0, math.ceil(quantile * len(ordered)) - 1)]


def summarize(events: list[dict[str, Any]], delivery: list[dict[str, Any]] | None) -> str:
    outcomes = Counter(event["outcome"] for event in events)
    durations = [event["duration_ms"] for event in events]
    lines = ["# Workflow report", "", f"Terminal tasks: {len(events)}", "", "## Outcomes"]
    for outcome, count in sorted(outcomes.items()):
        lines.append(f"- `{outcome}`: {count} / {len(events)} ({count / len(events):.1%})")
    lines.extend(
        [
            "",
            "## Runtime effort",
            f"- Recorded execution + validation duration p50 / p90: {percentile(durations, 0.5)} / {percentile(durations, 0.9)} ms",
        ]
    )
    sol_events = [event for event in events if event.get("worker") == "sol"]
    if sol_events:
        sol_times = [event["duration_ms"] for event in sol_events]
        lines.append(
            f"- Sol task duration p50 / p90: {percentile(sol_times, 0.5)} / "
            f"{percentile(sol_times, 0.9)} ms ({len(sol_times)} tasks)"
        )
    known_input = [
        event["usage"].get("input_tokens")
        for event in sol_events
        if isinstance(event["usage"].get("input_tokens"), int)
    ]
    lines.append(f"- Sol input-token coverage: {percentage(len(known_input), len(sol_events))}")
    mean_input = "n/a" if not known_input else f"{statistics.mean(known_input):,.0f}"
    lines.append(f"- Mean input tokens over reported Sol tasks: {mean_input} ({len(known_input)} tasks)")
    failures = [event for event in events if event["outcome"] in {
        "needs_brain", "infra_exhausted", "timed_out", "failed"
    }]
    if failures:
        reasons = Counter(
            event["reason_code"] for event in failures
            if isinstance(event.get("reason_code"), str) and event["reason_code"].strip()
        )
        lines.extend(["", "## Failure reasons", f"- Reason-code coverage: {percentage(reasons.total(), len(failures))}"])
        for reason, count in sorted(reasons.items()):
            lines.append(f"- `{reason}`: {count}")

    if delivery is not None:
        accepted = [row for row in delivery if row["accepted"] == "true"]
        released = [row for row in accepted if row["released"] == "true"]
        known_human_all = [row["human_minutes"] for row in delivery if row["human_minutes"] is not None]
        known_human = [row["human_minutes"] for row in accepted if row["human_minutes"] is not None]
        comparable = [
            row
            for row in accepted
            if row["human_minutes"] is not None and row["baseline_minutes"] is not None
        ]
        regression_known = [row for row in released if row["regression"]]
        rollback_known = [row for row in released if row["rolled_back"]]
        regressions = sum(row["regression"] == "true" for row in regression_known)
        rollbacks = sum(row["rolled_back"] == "true" for row in rollback_known)
        mean_time_all = f"{statistics.mean(known_human_all):.1f} minutes" if known_human_all else "n/a"
        mean_time = f"{statistics.mean(known_human):.1f} minutes" if known_human else "n/a"
        lines.extend(
            [
                "",
                "## Requirement delivery",
                f"- Accepted: {percentage(len(accepted), len(delivery))} of annotated requirements",
                f"- Released: {percentage(len(released), len(accepted))} of accepted requirements",
                f"- Regression: {percentage(regressions, len(regression_known))} (known for {len(regression_known)}/{len(released)} releases)",
                f"- Rolled back: {percentage(rollbacks, len(rollback_known))} (known for {len(rollback_known)}/{len(released)} releases)",
                f"- Mean hands-on time, all requirements: {mean_time_all} ({len(known_human_all)} / {len(delivery)} reported)",
                f"- Mean hands-on time, accepted requirements: {mean_time} ({len(known_human)} / {len(accepted)} reported)",
                f"- Matched manual baseline: {len(comparable)} / {len(accepted)} accepted requirements have both times recorded",
            ]
        )
        if comparable:
            saved = [row["baseline_minutes"] - row["human_minutes"] for row in comparable]
            lines.append(f"- Mean time saved versus recorded baseline: {statistics.mean(saved):.1f} minutes")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", required=True, type=Path, help="local OrchRuntime terminal events JSONL")
    parser.add_argument("--receipts", type=Path, help="optional matching task receipts JSONL for reason codes")
    parser.add_argument("--delivery-log", type=Path, help="optional private requirement-level CSV annotations")
    args = parser.parse_args()
    try:
        events = read_events(args.events)
        if args.receipts:
            attach_reasons(events, args.receipts)
        delivery = read_delivery_log(args.delivery_log) if args.delivery_log else None
    except (OSError, ValueError, csv.Error) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(summarize(events, delivery), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
