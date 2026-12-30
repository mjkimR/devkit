---
sources:
  CAP-GOV-evaluation-lifecycle: 8133b664632a28c28c8d58f04db36b375691f117
  CAP-WT-task-worktrees: 2246e03c5b6c0130bc0eb6323a2233b88adae35e
  UC-resolve-stale-activity-branches: 0f7dc54601803ba5a1f78d797158ca0c202a7370
title: Resolve stale activity branches
---

# Resolve stale activity branches

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

An idle activity branch stays available until you decide what to do with it. From the base checkout,
fetch branches created elsewhere, then run `uv run devkit worktree status --stale`.
A whole-workspace `uv run devkit rules check --phase hygiene` includes this report too.

## Check the evidence

With an authenticated `gh`, the report checks local and fetched `plan-*` and `dev-*` branches.
It compares the latest commit and the last pull request update, taking whichever came later.
Branches idle longer than `[worktree] stale_after` (default `14d`) appear oldest first.

- `WORKTREE_STALE_SKIPPED` means the check could not run. Check `gh auth status` and try again.
- A PR state of `unknown` means the lookup failed and only commit dates were available.
  Inspect the PR before deciding.

## Decide for each branch

- **Resume.** Use the reported command. If `unit=-`, locate the proposal or spec directory at the branch tip.
  For example, `uv run devkit worktree start plan-login --existing-branch origin/plan-login --unit docs/work/proposals/PROP-login`
  attaches the fetched branch. If `WORKTREE_BRANCH_OUT_OF_SYNC` appears, inspect both histories and reconcile
  them before retrying.
- **Keep.** Leave the branch in place. Subsequent checks can flag it again.
- **Discard.** Confirm the branch and the remote copies to remove. For Development of a proposal still accepted
  on the base, record the decision to supersede or abandon it there first. First preserve any decision for future cases
  found only on this branch in an intent record on the base. If you cannot do so, keep the branch.
  Close the open PR and remove the
  authorized remote copies separately. If a local branch remains, use
  `uv run devkit worktree finish plan-login --discard` from the base. This deletes unmerged work.

For `WORKTREE_DIRTY`, decide how to preserve the changes first. For `WORKTREE_LOCKED`, obtain permission to
unlock. For `WORKTREE_BASE_ON_BRANCH`, switch back to the recorded base. After a successful local discard,
look for `merged=no discarded=yes`.

## Sources

- [UC-resolve-stale-activity-branches](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-resolve-stale-activity-branches.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md)
- [CAP-GOV-evaluation-lifecycle](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-evaluation-lifecycle.md)
