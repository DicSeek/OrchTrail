# Manual Integration and Release

This runbook matches the OrchRuntime compatibility baseline in [compatibility.md](compatibility.md). It keeps candidate acceptance, integration, and primary-branch release as distinct decisions. Adapt repository-specific commands before use.

## Before integration

1. For a manual merge, verify `execution_state` is `ready`, `finalize_state` is `pending`, `acceptance` is `pass` and every required check passed. If the receipt is truncated, recover all required evidence before proceeding.
2. Inspect the candidate diff and the exact candidate commit (`second_review.candidate_oid` in the [example receipts](../examples/receipts.sample.jsonl)). Confirm the change stays within the task's allowed scope.
3. Confirm any required independent review passed for that same candidate. An unavailable or inconclusive review is not approval.
4. Explicitly decide to merge or discard. Use the receipt's decision token with OrchRuntime finalization; do not infer merge approval from `ready`.
5. Confirm cleanup completed. If the integration ref advanced, inspect the new tip before starting release checks.

Connect an MCP client to `orch serve --config <absolute-path-to-orch.toml> --stdio` using the same config as the CLI. Keep `orch/integration` unchecked in all worktrees. After approval, call MCP `task_finalize` with the following arguments, replacing the placeholders locally. Use a fresh UUID for the decision and retain it for idempotent retries of that same request. To reject the task, choose `discard` instead of `merge`.

```json
{
  "request_id": "<new-decision-UUID>",
  "id": "<receipt.id>",
  "action": "merge",
  "decision_token": "<receipt.decision_token>",
  "cleanup": "remove"
}
```

If the target changes, collect a fresh receipt and review again before a new decision. Confirm `finalize_state` is `merged` and compare `commit_sha` with the local integration tip. If `cleanup_state` is `cleanup_pending`, resolve the outstanding worktree use and let the scheduler retry cleanup. The merge may already have succeeded.

## Promote the integration tip manually

Run from a clean repository checkout. Replace `main` if the repository uses another primary branch. The example uses a temporary detached worktree so release checks run against the frozen candidate, not whichever commit is checked out later. `cargo test` and `cargo fmt` below are Rust-only examples; replace them with the complete required release-check list for the target repository before using this runbook.

Start on `main`. Pause integration writes during the release. Enter the full integration commit ID you have already reviewed when prompted.

```powershell
function Assert-ReleaseCheckout {
  $branch = git symbolic-ref --quiet HEAD
  if ($LASTEXITCODE -ne 0 -or $branch -ne 'refs/heads/main') { throw 'Start on main.' }
  $changes = git status --porcelain
  if ($LASTEXITCODE -ne 0 -or $changes) { throw 'Cannot confirm a clean checkout.' }
}
Assert-ReleaseCheckout
$primaryBefore = git rev-parse --verify refs/heads/main
if ($LASTEXITCODE -ne 0) { throw 'Cannot resolve main.' }
$candidate = git rev-parse --verify refs/heads/orch/integration
if ($LASTEXITCODE -ne 0) { throw 'Cannot resolve integration.' }
if ((Read-Host 'Approved integration commit ID') -ne $candidate) { throw 'Unapproved candidate.' }
git merge-base --is-ancestor $primaryBefore $candidate
if ($LASTEXITCODE -ne 0) { throw 'Primary branch is not an ancestor of integration; stop and review the divergence.' }
if (!(Test-Path Env:TEMP)) { throw 'TEMP is unavailable for the verification worktree.' }
$verifyPath = Join-Path $env:TEMP ("workflow-release-" + [guid]::NewGuid().ToString())
git worktree add --detach $verifyPath $candidate
if ($LASTEXITCODE -ne 0) { throw 'Could not create a verification worktree.' }
Push-Location -LiteralPath $verifyPath -ErrorAction Stop
try {
  cargo test --locked
  if ($LASTEXITCODE -ne 0) { throw 'Release tests failed.' }
  cargo fmt --all -- --check
  if ($LASTEXITCODE -ne 0) { throw 'Formatting check failed.' }
} finally {
  Pop-Location
  git worktree remove $verifyPath
  if ($LASTEXITCODE -ne 0) { throw 'Inspect the verification worktree before proceeding.' }
}
Assert-ReleaseCheckout
if ((git rev-parse refs/heads/main) -ne $primaryBefore) { throw 'Primary branch moved during validation; restart the review.' }
if ((git rev-parse refs/heads/orch/integration) -ne $candidate) { throw 'Integration moved during validation; rerun checks on the new candidate.' }
git merge --ff-only $candidate
if ($LASTEXITCODE -ne 0) { throw 'Fast-forward failed; do not force the update.' }
if ((git rev-parse HEAD) -ne $candidate) { throw 'Unexpected main tip. Inspect before publishing.' }
Write-Output "Local main advanced from $primaryBefore to $candidate"
```

If any command fails, stop. Do not force-push, reset, or create a merge commit to bypass the fast-forward guard. If integration changed after checks ran, freeze the new candidate and rerun the release checks. Keep the pre-release primary commit for a deliberate revert if a post-release regression is found.

This is a local branch promotion procedure; it does not publish a remote release. Tagging, deployment, and rollback of deployed services require separate repository-specific authorization and runbooks.
