import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from demo import run_demo
from tools.workflow_report import attach_reasons, read_delivery_log, read_events, read_json_lines, summarize


ROOT = Path(__file__).resolve().parents[1]
TASK_IDS = [f"example-task-{number:03}" for number in range(1, 6)]
OFFLINE_RUN = """
import runpy
import sys

def require_local(event, args):
    if event.startswith('socket.') or event in ('subprocess.Popen', 'os.system'):
        raise AssertionError(event)

sys.addaudithook(require_local)
runpy.run_path('demo.py', run_name='__main__')
"""


class DemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        cls.output = run_demo(cls.root)
        cls.briefs = [record for _, record in read_json_lines(cls.root / "briefs.jsonl")]
        cls.events = read_events(cls.root / "events.jsonl")
        cls.receipts = [record for _, record in read_json_lines(cls.root / "receipts.jsonl")]
        cls.integrations = [record for _, record in read_json_lines(cls.root / "integrations.jsonl")]

    def test_five_tasks_match_v1_contracts(self):
        for name, records in (("task-brief", self.briefs), ("terminal-event", self.events)):
            schema = ROOT / "schemas" / f"{name}-v1.schema.json"
            validator = Draft202012Validator(json.loads(schema.read_text(encoding="utf-8")))
            for record in records:
                validator.validate(record)
        self.assertEqual([brief["request_id"] for brief in self.briefs], TASK_IDS)
        self.assertEqual([event["task_id"] for event in self.events], TASK_IDS)
        self.assertEqual([receipt["id"] for receipt in self.receipts], TASK_IDS)
        for brief, event, receipt in zip(self.briefs, self.events, self.receipts, strict=True):
            with self.subTest(task=receipt["id"]):
                self.assertEqual(event["repo_id"], brief["repo_id"])
                self.assertEqual(event["kind"], brief["kind"])
                self.assertCountEqual(event["checks"], brief["checks"])
                self.assertEqual(event["checks"], receipt["checks"])
                self.assertEqual(receipt["attempts"][-1], receipt["checks"])
                self.assertRegex(receipt["candidate_oid"], r"^[0-9a-f]{40}$")
                self.assertEqual(receipt["second_review"]["candidate_oid"], receipt["candidate_oid"])
                self.assertIn(receipt["candidate_oid"][:12], self.output)

    def test_passing_checks_only_allow_the_approved_candidate(self):
        samples = read_json_lines(ROOT / "examples/receipts.sample.jsonl")
        for (_, sample), receipt in zip(samples, self.receipts[:2], strict=True):
            for key in ("id", "execution_state", "finalize_state", "reason_code", "acceptance"):
                self.assertEqual(receipt[key], sample[key])
            self.assertEqual(receipt["second_review"]["status"], sample["second_review"]["status"])
            self.assertEqual(set(receipt["checks"].values()), {"pass"})
        self.assertEqual(self.receipts[0]["checks"], self.receipts[1]["checks"])
        self.assertEqual(self.briefs[1]["second_review"], "always")
        self.assertRegex(self.output, r"example-task-001\s+pass\s+not_required\s+ready\s+pending")
        self.assertRegex(self.output, r"example-task-002\s+pass\s+inconclusive\s+needs_brain\s+pending")
        self.assertRegex(self.output, r"002\s+[^\n]+second_review_unavailable")
        self.assertEqual(len(self.integrations), 1)
        self.assertEqual(self.integrations[0]["task_id"], TASK_IDS[0])
        self.assertEqual(self.integrations[0]["candidate_oid"], self.receipts[0]["candidate_oid"])

    def test_repair_keeps_one_task_and_both_check_results(self):
        repaired = self.receipts[2]
        first, second = repaired["attempts"]
        self.assertIn("fail", first.values())
        self.assertEqual(set(second.values()), {"pass"})
        self.assertEqual(repaired["quality_repairs"], 1)
        self.assertEqual(repaired["execution_state"], "ready")

    def test_scope_violation_is_named_and_blocks_integration(self):
        blocked = self.receipts[3]
        self.assertEqual(blocked["out_of_scope"], ["src/lib.rs"])
        self.assertEqual(blocked["execution_state"], "needs_brain")
        self.assertIn("src/lib.rs", self.output)
        baseline = self.root / "baseline" / blocked["id"]
        candidate = self.root / blocked["id"]
        self.assertEqual((baseline / "src/lib.rs").read_bytes(), b"pub fn sample() {}\n")
        self.assertNotIn(b"## Install", (baseline / "README.md").read_bytes())
        for path in ("src/lib.rs", "README.md"):
            self.assertNotEqual((candidate / path).read_bytes(), (baseline / path).read_bytes())

    def test_recovery_does_not_inflate_executions_or_delivery(self):
        recovered = self.receipts[4]
        saved_id = (self.root / "last-task.txt").read_text(encoding="utf-8").strip()
        self.assertEqual(saved_id, recovered["id"])
        self.assertIn(f"Reopened {saved_id}", self.output)
        self.assertEqual(recovered["execution_state"], "ready")
        self.assertEqual(len(recovered["attempts"]), 1)
        self.assertEqual(sum(len(record["attempts"]) for record in self.receipts), 6)
        events = read_events(self.root / "events.jsonl")
        attach_reasons(events, self.root / "receipts.jsonl")
        delivery = read_delivery_log(self.root / "delivery.csv")
        self.assertEqual(len(delivery), 1)
        self.assertEqual(delivery[0]["accepted"], "true")
        self.assertEqual(delivery[0]["released"], "false")
        self.assertEqual(delivery[0]["regression"], "")
        self.assertIsNone(delivery[0]["human_minutes"])
        report = summarize(events, delivery)
        self.assertIn("Terminal tasks: 5", report)
        self.assertIn("`second_review_unavailable`: 1", report)
        self.assertIn(report.strip(), self.output)

    def test_offline_cli_is_repeatable_and_cleans_up(self):
        with tempfile.TemporaryDirectory() as directory:
            env = dict.fromkeys(("TEMP", "TMP", "TMPDIR", "HOME", "USERPROFILE"), directory)
            if "SystemRoot" in os.environ:
                env["SystemRoot"] = os.environ["SystemRoot"]
            outputs = []
            for _ in range(2):
                result = subprocess.run(
                    [sys.executable, "-S", "-X", "utf8", "-c", OFFLINE_RUN], cwd=ROOT, env=env,
                    stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", timeout=60,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(result.stdout.startswith("OFFLINE SIMULATION"))
                self.assertIn(self.output.strip(), result.stdout)
                self.assertEqual(list(Path(directory).iterdir()), [])
                outputs.append(result.stdout)
            self.assertEqual(*outputs)


if __name__ == "__main__":
    unittest.main()
