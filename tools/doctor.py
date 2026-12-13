#!/usr/bin/env python3
"""Check local prerequisites for the offline demo and live OrchRuntime setup."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BRIEF = ROOT / "examples" / "task-brief.example.json"
VERSION_PATTERN = re.compile(r"\b[0-9]+(?:\.[0-9A-Za-z+-]+)+\b")


@dataclass(frozen=True)
class Check:
    area: str
    name: str
    status: str
    detail: str
    fix: str = ""


def command_version(command: str | Path, timeout: float = 5) -> str | None:
    """Return only a version token; never display arbitrary command output."""
    try:
        result = subprocess.run(
            [str(command), "--version"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
            shell=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    match = VERSION_PATTERN.search(result.stdout + " " + result.stderr)
    return match.group(0) if match else None


def _read_config(path: Path) -> tuple[dict, str]:
    if tomllib is None:
        return {}, "unsupported"
    try:
        with path.open("rb") as stream:
            value = tomllib.load(stream)
    except FileNotFoundError:
        return {}, "missing"
    except (OSError, tomllib.TOMLDecodeError):
        return {}, "invalid"
    if not isinstance(value, dict):
        return {}, "invalid"
    return value, "ok"


def _read_brief(path: Path) -> tuple[dict, str]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {}, "invalid"
    if not isinstance(value, dict):
        return {}, "invalid"
    return value, "ok"


def _repository_status(root: str, target_ref: str) -> str:
    path = Path(root).expanduser()
    if not path.is_dir():
        return "missing"
    if not target_ref.startswith("refs/"):
        return "missing_ref"
    try:
        repository = subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--show-toplevel"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=5,
            check=False,
            shell=False,
        )
        if repository.returncode != 0:
            return "not_git"
        reference = subprocess.run(
            ["git", "-C", str(path), "show-ref", "--verify", "--quiet", target_ref],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=5,
            check=False,
            shell=False,
        )
    except (OSError, subprocess.SubprocessError):
        return "error"
    return "ok" if reference.returncode == 0 else "missing_ref"


def run_diagnostics(
    config_path: Path,
    brief_path: Path = DEFAULT_BRIEF,
    runtime_path: str | None = None,
) -> list[Check]:
    checks: list[Check] = []

    python_ok = sys.version_info >= (3, 11)
    checks.append(
        Check(
            "Offline demo",
            "Python",
            "PASS" if python_ok else "FAIL",
            f"Python {sys.version_info.major}.{sys.version_info.minor}",
            "Install Python 3.11 or newer, then rerun this command." if not python_ok else "",
        )
    )
    demo_ok = (ROOT / "demo.py").is_file()
    checks.append(
        Check(
            "Offline demo",
            "Demo files",
            "PASS" if demo_ok else "FAIL",
            "Offline demo entry point is available." if demo_ok else "Offline demo entry point is missing.",
            "Restore demo.py from the project checkout." if not demo_ok else "",
        )
    )
    checks.append(
        Check(
            "Offline demo",
            "External services",
            "PASS",
            "The offline demo uses the Python standard library; Git, OrchRuntime and credentials are not required.",
        )
    )

    git_command = shutil.which("git")
    git_version = command_version(git_command) if git_command else None
    checks.append(
        Check(
            "Live setup",
            "Git",
            "PASS" if git_version else "FAIL",
            f"Git {git_version} is available." if git_version else "Git was not found or did not report a version.",
            "Install Git and make sure git is available on PATH." if not git_version else "",
        )
    )

    selected_runtime = runtime_path or shutil.which("orch") or shutil.which("orch.exe")
    runtime_version = command_version(selected_runtime) if selected_runtime else None
    checks.append(
        Check(
            "Live setup",
            "OrchRuntime",
            "PASS" if runtime_version else "FAIL",
            f"A local OrchRuntime CLI reports version {runtime_version}."
            if runtime_version
            else "No local OrchRuntime CLI version could be read.",
            "Install the pinned OrchRuntime build and add orch to PATH, or pass its executable with --runtime."
            if not runtime_version
            else "",
        )
    )

    config, config_state = _read_config(config_path)
    if config_state == "missing":
        checks.append(
            Check(
                "Live setup",
                "Repository registration",
                "FAIL",
                "No local OrchRuntime configuration file was found.",
                "Copy examples/orch.example.toml to a private orch.toml, then set repos.<repo_id>.root.",
            )
        )
        checks.append(
            Check(
                "Live setup",
                "Check names",
                "SKIP",
                "Cannot compare brief check names until a valid configuration is available.",
            )
        )
        checks.append(
            Check(
                "Live setup",
                "Writer settings",
                "SKIP",
                "Cannot inspect writer settings until a valid configuration is available.",
            )
        )
        checks.append(
            Check("Live setup", "Reviewer settings", "SKIP", "Cannot inspect reviewer settings until a valid configuration is available.")
        )
    elif config_state == "unsupported":
        checks.append(
            Check(
                "Live setup",
                "Repository registration",
                "SKIP",
                "This Python version cannot parse TOML configuration files.",
                "Install Python 3.11 or newer, then rerun this command.",
            )
        )
        checks.append(
            Check("Live setup", "Check names", "SKIP", "Cannot compare check names with this Python version.")
        )
        checks.append(
            Check("Live setup", "Writer settings", "SKIP", "Cannot inspect writer settings with this Python version.")
        )
        checks.append(
            Check("Live setup", "Reviewer settings", "SKIP", "Cannot inspect reviewer settings with this Python version.")
        )
    elif config_state == "invalid":
        checks.append(
            Check(
                "Live setup",
                "Repository registration",
                "FAIL",
                "The local configuration could not be parsed as TOML.",
                "Correct the TOML syntax in your private config and rerun the diagnostic.",
            )
        )
        checks.append(
            Check("Live setup", "Check names", "SKIP", "Cannot compare check names in an invalid config.")
        )
        checks.append(
            Check("Live setup", "Writer settings", "SKIP", "Cannot inspect writer settings in an invalid config.")
        )
        checks.append(
            Check("Live setup", "Reviewer settings", "SKIP", "Cannot inspect reviewer settings in an invalid config.")
        )
    else:
        repos = config.get("repos")
        brief, brief_state = _read_brief(brief_path)
        repo_id = brief.get("repo_id") if brief_state == "ok" else None
        repo = repos.get(repo_id) if isinstance(repos, dict) and isinstance(repo_id, str) else None
        if isinstance(repo, dict):
            repo_fields_ready = (
                isinstance(repo.get("root"), str)
                and bool(repo.get("root").strip())
                and isinstance(repo.get("target_ref"), str)
                and bool(repo.get("target_ref").strip())
            )
            repo_state = (
                _repository_status(repo["root"], repo["target_ref"])
                if repo_fields_ready
                else "missing_fields"
            )
            repo_ready = repo_state == "ok"
            repo_detail = {
                "ok": "The example task repository and target ref are available.",
                "missing": "The configured repository root does not exist.",
                "not_git": "The configured repository root is not a Git worktree.",
                "missing_ref": "The configured target ref does not exist in the repository.",
                "error": "Git could not verify the configured repository and target ref.",
                "missing_fields": "The example task repository root or target ref is missing.",
            }[repo_state]
            checks.append(
                Check(
                    "Live setup",
                    "Repository registration",
                    "PASS" if repo_ready else "FAIL",
                    repo_detail,
                    "Set repos.<repo_id>.root and repos.<repo_id>.target_ref in the private config."
                    if not repo_ready
                    else "",
                )
            )
            configured_checks = repo.get("checks")
            task_checks = brief.get("checks") if isinstance(brief.get("checks"), list) else None
            names_match = isinstance(configured_checks, dict) and isinstance(task_checks, list) and bool(task_checks) and all(
                isinstance(name, str) and name in configured_checks for name in task_checks
            )
            checks.append(
                Check(
                    "Live setup",
                    "Check names",
                    "PASS" if names_match else "FAIL",
                    "The example task's named checks are registered."
                    if names_match
                    else "The example task has no valid check names or one or more names are not registered.",
                    "Align checks in the brief with repos.<repo_id>.checks in the private config."
                    if not names_match
                    else "",
                )
            )
        else:
            checks.append(
                Check(
                    "Live setup",
                    "Repository registration",
                    "FAIL",
                    "The example task repository is not registered in the local configuration.",
                    "Add repos.<repo_id> for the example task and set its private repository root path.",
                )
            )
            checks.append(
                Check(
                    "Live setup",
                    "Check names",
                    "SKIP",
                    "Cannot compare checks because the example task repository is not registered.",
                    "Add the repository first, then rerun this diagnostic.",
                )
            )

        workers = config.get("workers")
        writer = workers.get("sol") if isinstance(workers, dict) else None
        writer_configured = (
            isinstance(writer, dict)
            and isinstance(writer.get("provider"), str)
            and bool(writer.get("provider").strip())
            and isinstance(writer.get("model"), str)
            and bool(writer.get("model").strip())
        )
        if writer_configured:
            credential_env = writer.get("credential_env")
            credential_ready = (
                not credential_env
                or (isinstance(credential_env, str) and bool(os.environ.get(credential_env)))
            )
            checks.append(
                Check(
                    "Live setup",
                    "Writer settings",
                    "PASS" if credential_ready else "WARN",
                    "Writer provider and model are configured. Credential presence was checked without displaying its value."
                    if credential_ready
                    else "Writer settings exist, but the configured credential environment variable is empty or invalid.",
                    "Set the credential in the environment used to start OrchRuntime; do not put the secret in TOML."
                    if not credential_ready
                    else "",
                )
            )
        else:
            checks.append(
                Check(
                    "Live setup",
                    "Writer settings",
                    "FAIL",
                    "No complete workers.sol provider and model settings were found.",
                    "Configure workers.sol.provider and workers.sol.model in the private OrchRuntime config.",
                )
            )

        review_mode = brief.get("second_review") if brief_state == "ok" else None
        if review_mode in (None, "off"):
            checks.append(
                Check("Live setup", "Reviewer settings", "SKIP", "The selected brief does not require an independent reviewer.")
            )
        else:
            reviewer = workers.get("hydrogen") if isinstance(workers, dict) else None
            reviewer_ready = isinstance(reviewer, dict) and (
                (isinstance(reviewer.get("gemlatch_bin"), str) and bool(reviewer["gemlatch_bin"].strip()))
                or (isinstance(reviewer.get("command"), str) and bool(reviewer["command"].strip()))
                or (
                    isinstance(reviewer.get("provider"), str)
                    and bool(reviewer["provider"].strip())
                    and isinstance(reviewer.get("model"), str)
                    and bool(reviewer["model"].strip())
                )
            )
            writer_reviewer_same = (
                isinstance(writer, dict)
                and isinstance(reviewer, dict)
                and all(writer.get(key) == reviewer.get(key) for key in ("provider", "model"))
                and bool(writer.get("provider"))
                and bool(writer.get("model"))
                and not reviewer.get("gemlatch_bin")
                and not reviewer.get("command")
            )
            reviewer_ready = reviewer_ready and not writer_reviewer_same
            checks.append(
                Check(
                    "Live setup",
                    "Reviewer settings",
                    "PASS" if reviewer_ready else "FAIL",
                    "Reviewer settings are present; runtime availability is not tested."
                    if reviewer_ready
                    else "The selected brief requires an independent reviewer; reviewer settings are missing or duplicate the writer provider/model.",
                    "Configure workers.hydrogen with the independent reviewer executable or provider in the private config."
                    if not reviewer_ready
                    else "",
                )
            )

    return checks


def format_report(checks: list[Check]) -> str:
    lines = ["ORCHTRAIL LOCAL DIAGNOSTIC", "Read-only: no tasks dispatched; no configured checks or workers run.", ""]
    current_area = None
    for check in checks:
        if current_area != check.area:
            current_area = check.area
            lines.append(current_area)
        lines.append(f"  [{check.status}] {check.name}: {check.detail}")
        if check.fix:
            lines.append(f"         Fix: {check.fix}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("orch.toml"),
        help="private local OrchRuntime TOML config (default: ./orch.toml)",
    )
    parser.add_argument(
        "--brief",
        type=Path,
        default=DEFAULT_BRIEF,
        help="task brief whose repo and check names should be diagnosed",
    )
    parser.add_argument("--runtime", help="local OrchRuntime executable; only its --version is queried")
    args = parser.parse_args(argv)
    checks = run_diagnostics(args.config, args.brief, args.runtime)
    print(format_report(checks), end="")
    return 1 if any(check.status == "FAIL" for check in checks) else 0


if __name__ == "__main__":
    raise SystemExit(main())
