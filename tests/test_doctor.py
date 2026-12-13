import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import doctor


class DoctorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.config = self.root / "orch.toml"
        self.brief = self.root / "brief.json"
        self.brief.write_text(
            json.dumps({"repo_id": "sample", "checks": ["test", "format"], "second_review": "key_only"}),
            encoding="utf-8",
        )
        self.repository_check = patch.object(doctor, "_repository_status", return_value="ok")
        self.repository_check.start()
        self.addCleanup(self.repository_check.stop)

    def tearDown(self):
        self.directory.cleanup()

    def write_config(self, *, registered=True, checks=("test", "format"), writer=True, secret=None):
        repo_section = (
            '[repos.sample]\nroot = "C:\\\\private\\\\repo"\ntarget_ref = "refs/heads/integration"\n'
            '[repos.sample.checks]\n' + "\n".join(f'{name} = ["tool", "{name}"]' for name in checks) + "\n"
            if registered
            else ""
        )
        writer_section = (
            '[workers.sol]\nprovider = "provider"\nmodel = "model"\n'
            'credential_env = "DOCTOR_TEST_SECRET"\n'
            if writer
            else ""
        )
        self.config.write_text(repo_section + writer_section, encoding="utf-8")
        if secret is not None:
            self.enterContext(patch.dict(os.environ, {"DOCTOR_TEST_SECRET": secret}))

    def checks_by_name(self, checks):
        return {check.name: check for check in checks}

    def test_missing_runtime_has_actionable_fix_and_offline_demo_stays_available(self):
        checks = doctor.run_diagnostics(self.config, self.brief, runtime_path="missing-orch-executable")
        by_name = self.checks_by_name(checks)
        self.assertEqual(by_name["OrchRuntime"].status, "FAIL")
        self.assertIn("Install the pinned OrchRuntime", by_name["OrchRuntime"].fix)
        self.assertEqual(by_name["Python"].status, "PASS")
        self.assertEqual(by_name["Demo files"].status, "PASS")
        self.assertEqual(by_name["External services"].status, "PASS")

    def test_unregistered_repository_has_remediation(self):
        self.write_config(registered=False)
        checks = self.checks_by_name(doctor.run_diagnostics(self.config, self.brief, runtime_path="missing"))
        self.assertEqual(checks["Repository registration"].status, "FAIL")
        self.assertIn("repos.<repo_id>", checks["Repository registration"].fix)

    def test_mismatched_check_names_have_remediation(self):
        self.write_config(checks=("test",))
        checks = self.checks_by_name(doctor.run_diagnostics(self.config, self.brief, runtime_path="missing"))
        self.assertEqual(checks["Check names"].status, "FAIL")
        self.assertIn("repos.<repo_id>.checks", checks["Check names"].fix)

    def test_missing_writer_settings_have_remediation(self):
        self.write_config(writer=False)
        checks = self.checks_by_name(doctor.run_diagnostics(self.config, self.brief, runtime_path="missing"))
        self.assertEqual(checks["Writer settings"].status, "FAIL")
        self.assertIn("workers.sol.provider", checks["Writer settings"].fix)

    def test_required_reviewer_settings_are_checked(self):
        self.write_config()
        checks = self.checks_by_name(doctor.run_diagnostics(self.config, self.brief, runtime_path="missing"))
        self.assertEqual(checks["Reviewer settings"].status, "FAIL")
        self.assertIn("workers.hydrogen", checks["Reviewer settings"].fix)

    def test_reviewer_cannot_duplicate_writer_provider_and_model(self):
        self.write_config()
        with self.config.open("a", encoding="utf-8") as stream:
            stream.write('\n[workers.hydrogen]\nprovider = "provider"\nmodel = "model"\n')
        checks = self.checks_by_name(doctor.run_diagnostics(self.config, self.brief, runtime_path="missing"))
        self.assertEqual(checks["Reviewer settings"].status, "FAIL")

    def test_missing_task_checks_do_not_report_pass(self):
        self.write_config()
        self.brief.write_text(json.dumps({"repo_id": "sample", "second_review": "off"}), encoding="utf-8")
        checks = self.checks_by_name(doctor.run_diagnostics(self.config, self.brief, runtime_path="missing"))
        self.assertEqual(checks["Check names"].status, "FAIL")

    def test_repository_path_must_exist_and_target_ref_must_be_valid(self):
        self.repository_check.stop()
        self.assertEqual(doctor._repository_status(str(self.root / "missing"), "refs/heads/main"), "missing")
        self.assertEqual(doctor._repository_status(str(self.root), "--help"), "missing_ref")

    def test_repository_and_target_ref_are_checked_with_git(self):
        self.repository_check.stop()
        self.write_config()
        git_repository = unittest.mock.Mock(returncode=0)
        git_ref = unittest.mock.Mock(returncode=1)
        with patch.object(doctor.subprocess, "run", side_effect=[git_repository, git_ref]) as run:
            result = doctor._repository_status(str(self.root), "refs/heads/missing")
        self.assertEqual(result, "missing_ref")
        self.assertEqual(run.call_args.args[0][-2:], ["--quiet", "refs/heads/missing"])
        self.assertFalse(run.call_args.kwargs["shell"])

    def test_configured_reviewer_settings_pass(self):
        self.write_config()
        with self.config.open("a", encoding="utf-8") as stream:
            stream.write('\n[workers.hydrogen]\ngemlatch_bin = "gemlatch"\n')
        checks = self.checks_by_name(doctor.run_diagnostics(self.config, self.brief, runtime_path="missing"))
        self.assertEqual(checks["Reviewer settings"].status, "PASS")

    def test_repository_target_ref_is_required(self):
        self.write_config()
        self.config.write_text(
            self.config.read_text(encoding="utf-8").replace('target_ref = "refs/heads/integration"\n', ""),
            encoding="utf-8",
        )
        checks = self.checks_by_name(doctor.run_diagnostics(self.config, self.brief, runtime_path="missing"))
        self.assertEqual(checks["Repository registration"].status, "FAIL")
        self.assertIn("target_ref", checks["Repository registration"].fix)

    def test_private_values_and_paths_never_appear_in_output(self):
        self.write_config(secret="top-secret-value")
        output = doctor.format_report(
            doctor.run_diagnostics(self.config, self.brief, runtime_path="missing")
        )
        self.assertNotIn("top-secret-value", output)
        self.assertNotIn("C:\\\\private", output)
        self.assertNotIn(str(self.config), output)

    def test_version_command_only_exposes_version_token(self):
        completed = unittest.mock.Mock(returncode=0, stdout="orch 0.9.2 private-path", stderr="")
        with patch.object(doctor.subprocess, "run", return_value=completed) as run:
            version = doctor.command_version("fake-orch")
        self.assertEqual(version, "0.9.2")
        self.assertEqual(run.call_args.args[0], ["fake-orch", "--version"])
        self.assertFalse(run.call_args.kwargs["shell"])

    def test_report_states_that_no_task_or_check_is_run(self):
        output = doctor.format_report([])
        self.assertIn("no tasks dispatched", output)
        self.assertIn("no configured checks or workers run", output)

    def test_main_returns_failure_for_incomplete_live_setup(self):
        self.write_config(registered=False, writer=False)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = doctor.main(["--config", str(self.config), "--brief", str(self.brief), "--runtime", "missing"])
        self.assertEqual(result, 1)
        self.assertIn("ORCHTRAIL LOCAL DIAGNOSTIC", output.getvalue())


if __name__ == "__main__":
    unittest.main()
