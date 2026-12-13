# Environment Doctor

Run the local read-only checks from the repository root before setting up a live task:

```powershell
python .\tools\doctor.py
python .\tools\doctor.py --config .\orch.toml
python .\tools\doctor.py --config .\orch.toml --runtime C:\path\to\orch.exe --brief .\examples\task-brief.example.json
```

The default config path is `orch.toml` in the current directory. The default brief is the bundled example. The command reports offline-demo and live-setup requirements separately. It checks Python, Git, whether a local OrchRuntime executable can report a version, whether the selected brief's repository is a Git worktree with the configured target ref, whether named checks are registered, and whether writer and required reviewer settings are present. It does not verify that the runtime commit matches the documented compatibility pin; check that manually before dispatch.

The doctor does not dispatch tasks, run configured check commands, read credential values, or make network requests. It reads only the selected TOML and brief, checks `python --version` and `git --version`, runs Git read-only queries for the configured worktree and ref, and invokes the selected local runtime with `--version`. The selected runtime executable is run, so pass only a trusted local executable. Keep its output private if it contains local file paths.

| Result | Meaning and next step |
| --- | --- |
| OrchRuntime missing | Install the pinned version described in [compatibility](compatibility.md), then put `orch` on `PATH` or pass `--runtime`. |
| Repository not registered | Add the brief's `repo_id` under `[repos.<repo_id>]` in the private runtime config and set its root and target ref. |
| Check name mismatch | Add each brief check under `[repos.<repo_id>.checks]`, or correct the brief to use the registered check names. The doctor does not run the commands. |
| Repository root or target ref invalid | Set `repos.<repo_id>.root` to an existing Git worktree and `repos.<repo_id>.target_ref` to an existing ref such as `refs/heads/integration` in the private runtime config. |
| Writer not configured | Configure the writer under `[workers.sol]` in the private runtime config and set required credentials in the local environment. Never put secrets in the config or diagnostic output. |
| Reviewer missing | Configure reviewer-specific settings under `[workers.hydrogen]` if the brief's `second_review` is not `off`; a required unavailable review must block integration. The diagnostic flags a reviewer that duplicates the writer's provider and model, but does not verify that reviewer credentials or services work. |

The offline demo has no dependency on Git, OrchRuntime, a config file, a worker or network access. If live setup is incomplete, run `python demo.py` to explore the synthetic scenarios.

See the [captured sample output](doctor-output.example.txt) from a Windows environment without OrchRuntime or a local config. It contains no local paths, credential values or task data. Its failing live-setup checks are expected for that environment; they do not affect the offline demo.
