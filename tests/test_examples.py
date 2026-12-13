import json
import re
import tomllib
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from jsonschema import Draft202012Validator

from tools.workflow_report import read_events


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def validator(name):
    path = ROOT / "schemas" / f"{name}-v1.schema.json"
    schema = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


class ExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.brief = json.loads((EXAMPLES / "task-brief.example.json").read_text(encoding="utf-8"))
        cls.config = tomllib.loads((EXAMPLES / "orch.example.toml").read_text(encoding="utf-8"))
        cls.brief_validator = validator("task-brief")
        cls.events = read_events(EXAMPLES / "events.sample.jsonl")

    def test_quickstart_uses_registered_checks_and_manual_integration(self):
        self.brief_validator.validate(self.brief)
        self.assertEqual(self.config["schema_version"], 1)
        repo = self.config["repos"][self.brief["repo_id"]]
        self.assertEqual(repo["target_ref"], "refs/heads/orch/integration")
        self.assertCountEqual(self.brief["checks"], repo["checks"].keys())
        self.assertNotIn("auto_merge", self.brief)
        self.assertEqual(self.brief["allowed_globs"], ["README.md"])
        for command in repo["checks"].values():
            self.assertIsInstance(command, list)
            self.assertTrue(command and all(isinstance(arg, str) and arg for arg in command))

    def test_brief_rejects_invalid_scope_and_fields(self):
        for change in (
            {"access": "read"}, {"repo_path": "C:/repo"}, {"context_files": ["../file"]},
            {"allowed_globs": ["src/../*"]}, {"forbidden_paths": ["/absolute"]},
            {"context_files": ["src/*.rs"]}, {"effort": "low"}, {"unexpected": True},
        ):
            with self.subTest(change=change):
                self.assertFalse(self.brief_validator.is_valid(self.brief | change))
        adhoc = self.brief.copy()
        del adhoc["repo_id"]
        self.assertFalse(self.brief_validator.is_valid(adhoc | {"repo_path": "relative"}))
        self.brief_validator.validate(adhoc | {"repo_path": r"C:\repos\sample-rust"})

    def test_terminal_events(self):
        event_validator = validator("terminal-event")
        for event in self.events:
            event_validator.validate(event)
            repo = self.config["repos"][event["repo_id"]]
            self.assertLessEqual(event["checks"].keys(), repo["checks"].keys())
        self.assertFalse(event_validator.is_valid(self.events[0] | {"outcome": "running"}))

    def test_receipts_match_events_and_show_review_block(self):
        events = {event["task_id"]: event for event in self.events}
        seen = set()
        lines = (EXAMPLES / "receipts.sample.jsonl").read_text(encoding="utf-8").splitlines()
        for line in lines:
            receipt = json.loads(line)
            event = events[receipt["id"]]
            self.assertNotIn(receipt["id"], seen)
            seen.add(receipt["id"])
            self.assertEqual(receipt["schema_version"], 1)
            self.assertEqual(receipt["execution_state"], event["outcome"])
            self.assertEqual(receipt["checks"], event["checks"])
            self.assertEqual(receipt["finalize_state"], "pending")
            self.assertEqual(receipt["decision_token"], "<redacted>")
            self.assertRegex(receipt["second_review"]["candidate_oid"], r"^[0-9a-f]{40}$")
            if event["outcome"] == "needs_brain":
                self.assertEqual(receipt["reason_code"], "second_review_unavailable")
                self.assertEqual(receipt["second_review"]["status"], "inconclusive")
            else:
                self.assertEqual(receipt["acceptance"], "pass")
                self.assertEqual(event["kind"], self.brief["kind"])
                self.assertEqual(event["repo_id"], self.brief["repo_id"])
                self.assertEqual(event["checks"], dict.fromkeys(self.brief["checks"], "pass"))
        self.assertEqual({events[task]["outcome"] for task in seen}, {"ready", "needs_brain"})

    def test_entry_points_share_demo_commands_and_runtime_baseline(self):
        english = (ROOT / "README.md").read_text(encoding="utf-8")
        chinese = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
        for page, alternate in ((english, "README.zh-CN.md"), (chinese, "README.md")):
            self.assertIn(f"]({alternate})", page.split("## ", 1)[0])
            for text in ("Python 3.11+", "python demo.py", "OFFLINE SIMULATION", "docs/ecosystem.md",
                         "docs/quickstart.md", "orch-runtime/tree/f1ebab7", "second_review_unavailable"):
                self.assertIn(text, page)
        commands = r"```(?:sh|powershell)\n(.*?)```"
        self.assertEqual(re.findall(commands, english, re.S), re.findall(commands, chinese, re.S))

    def test_local_markdown_links(self):
        for folder in (ROOT, ROOT / "docs", ROOT / "templates"):
            for path in folder.glob("*.md" if folder == ROOT else "**/*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                    target = urlsplit(link)
                    if not target.scheme and target.path:
                        self.assertTrue((path.parent / unquote(target.path)).exists(), f"{path}: {link}")
