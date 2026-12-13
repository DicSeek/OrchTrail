import json
import tempfile
import unittest
from pathlib import Path

from tools.workflow_report import attach_reasons, read_delivery_log, read_events, summarize


ROOT = Path(__file__).resolve().parents[1]


class WorkflowReportTests(unittest.TestCase):
    def test_receipts_supply_only_matching_reasons(self):
        events = read_events(ROOT / "examples/events.sample.jsonl")
        attach_reasons(events, ROOT / "examples/receipts.sample.jsonl")
        report = summarize(events, None)
        self.assertIn("Reason-code coverage: 1/3 (33.3%)", report)
        self.assertIn("`second_review_unavailable`: 1", report)
        self.assertNotIn("checks_passed", report)
        self.assertNotIn("decision_token", str(events))

    def test_mismatched_receipt_is_rejected(self):
        events = read_events(ROOT / "examples/events.sample.jsonl")
        events[0]["outcome"] = "failed"
        with self.assertRaisesRegex(ValueError, "outcomes disagree"):
            attach_reasons(events, ROOT / "examples/receipts.sample.jsonl")

    def test_sample_report_has_delivery_denominators_and_reason_coverage(self):
        events = read_events(ROOT / "examples/events.sample.jsonl")
        delivery = read_delivery_log(ROOT / "examples/delivery-log.example.csv")

        report = summarize(events, delivery)

        self.assertIn("Accepted: 1/2 (50.0%)", report)
        self.assertIn("Reason-code coverage: 0/3 (0.0%)", report)
        self.assertIn("Sol task duration p50 / p90", report)
        self.assertIn("Mean hands-on time, all requirements: 6.0 minutes (2 / 2 reported)", report)

    def test_missing_usage_field_is_rejected(self):
        event = {
            "task_id": "task-1",
            "outcome": "ready",
            "worker": None,
            "duration_ms": 0,
            "usage": {"input_tokens": None},
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text(json.dumps(event) + "\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "missing usage.cached_input_tokens"):
                read_events(path)

    def test_incomplete_followup_and_empty_cohorts(self):
        events = read_events(ROOT / "examples/events.sample.jsonl")
        header = (ROOT / "examples/delivery-log.example.csv").read_text(encoding="utf-8").splitlines()[0]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "delivery.csv"
            for row in ("", "rejected,false,false,,,,", "pending,true,true,,,,"):
                with self.subTest(row=row):
                    path.write_text(f"{header}\n{row}\n", encoding="utf-8")
                    report = summarize(events, read_delivery_log(path))
                    self.assertIn("Mean hands-on time, all requirements: n/a", report)
                    self.assertIn("Regression: n/a", report)
                    self.assertIn("Rolled back: n/a", report)

    def test_duplicate_task_is_rejected(self):
        line = (ROOT / "examples/events.sample.jsonl").read_text(encoding="utf-8").splitlines()[0]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text(f"{line}\n{line}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate task_id"):
                read_events(path)

    def test_boolean_token_count_is_rejected(self):
        event = {
            "task_id": "task-1",
            "outcome": "ready",
            "worker": None,
            "duration_ms": 0,
            "usage": {
                "input_tokens": True,
                "cached_input_tokens": None,
                "output_tokens": None,
                "reasoning_tokens": None,
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text(json.dumps(event) + "\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "usage.input_tokens"):
                read_events(path)

    def test_released_requirement_must_be_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "delivery.csv"
            path.write_text(
                "requirement_id,accepted,released,regression,rolled_back,human_minutes,baseline_minutes\n"
                "bad,false,true,false,false,,\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "must be accepted"):
                read_delivery_log(path)

    def test_extra_csv_fields_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "delivery.csv"
            path.write_text(
                "requirement_id,accepted,released,regression,rolled_back,human_minutes,baseline_minutes\n"
                "bad,true,false,,,3,,extra\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "header width"):
                read_delivery_log(path)


if __name__ == "__main__":
    unittest.main()
