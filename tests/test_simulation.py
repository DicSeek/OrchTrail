import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import demo
from tools import simulation
from tools.workflow_report import read_events, read_json_lines


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.brief = demo.make_brief("test-task")
        self.folder = self.root / "test-task"

    def test_changed_files_invalidate_approval_even_when_checks_still_pass(self):
        receipt = simulation.execute(self.root, self.brief)
        with (self.folder / "README.md").open("a", encoding="utf-8") as stream:
            stream.write("Unreviewed text\n")
        self.assertEqual(simulation.check_readme(self.folder), receipt["checks"])
        with self.assertRaisesRegex(ValueError, "candidate changed"):
            simulation.approve(self.root, self.brief, receipt)
        self.assertFalse((self.root / "integrations.jsonl").exists())

    def test_required_review_only_allows_the_reviewed_version(self):
        brief = demo.make_brief("test-task", require_review=True)

        def matching_review(brief, oid):
            return {"candidate_oid": oid, "status": "approved"}

        with patch.object(simulation, "simulated_review", matching_review):
            receipt = simulation.execute(self.root, brief)
        self.assertEqual(receipt["execution_state"], "ready")
        stale = receipt | {"second_review": {"status": "approved", "candidate_oid": "0" * 40}}
        with self.assertRaisesRegex(ValueError, "review_candidate_mismatch"):
            simulation.approve(self.root, brief, stale)
        self.assertFalse((self.root / "integrations.jsonl").exists())
        simulation.approve(self.root, brief, receipt)
        with self.assertRaisesRegex(ValueError, "already integrated"):
            simulation.approve(self.root, brief, receipt)

    def test_missing_review_cannot_be_overridden_by_ready_label(self):
        brief = demo.make_brief("test-task", require_review=True)
        receipt = simulation.execute(self.root, brief)
        with self.assertRaisesRegex(ValueError, "second_review_unavailable"):
            simulation.approve(self.root, brief, receipt | {"execution_state": "ready"})
        self.assertFalse((self.root / "integrations.jsonl").exists())

    def test_exhausted_repairs_do_not_override_failed_file_checks(self):
        with patch.object(simulation, "simulated_edit") as edit:
            receipt = simulation.execute(self.root, self.brief)
        self.assertEqual(edit.call_count, 2)
        self.assertEqual(receipt["quality_repairs"], 1)
        self.assertEqual(receipt["attempts"], [{"build_command": "fail", "test_command": "fail"}] * 2)
        self.assertEqual(receipt["acceptance"], "fail")
        self.assertEqual(receipt["execution_state"], "needs_brain")
        self.assertEqual(len(read_events(self.root / "events.jsonl")), 1)
        with self.assertRaisesRegex(ValueError, "checks_failed"):
            simulation.approve(self.root, self.brief, receipt)

    def test_scope_detects_added_and_deleted_files_and_respects_forbidden_paths(self):
        brief = self.brief | {"forbidden_paths": ["README.md"]}
        before = {"src/lib.rs": "base", "README.md": "base"}
        after = {"new.txt": "added", "README.md": "edited"}
        self.assertEqual(simulation.outside_scope(brief, before, after), ["README.md", "new.txt", "src/lib.rs"])

    def test_recovery_rejects_missing_and_ambiguous_ids(self):
        receipt = simulation.execute(self.root, self.brief)
        path = self.root / "receipts.jsonl"
        with self.assertRaisesRegex(ValueError, "found 0"):
            simulation.collect(path, "unknown-task")
        simulation.append_record(path, receipt)
        with self.assertRaisesRegex(ValueError, "found 2"):
            simulation.collect(path, receipt["id"])

    def test_cli_returns_failure_on_unexpected_approval_or_duplicate_event(self):
        dispatch = demo.dispatch

        def corrupt(root):
            previous = dispatch(root)
            record = next(read_json_lines(root / filename))[1]
            simulation.append_record(root / filename, record | {"task_id": demo.TASKS[1]})
            return previous

        for filename in ("integrations.jsonl", "events.jsonl"):
            with self.subTest(filename=filename), patch.object(demo, "dispatch", corrupt):
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as errors:
                    self.assertNotEqual(demo.main(), 0)
                self.assertIn("Demo failed", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
