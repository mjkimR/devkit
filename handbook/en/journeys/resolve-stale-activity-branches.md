---
sources:
  CAP-GOV-evaluation-lifecycle: d8dbaa871872b092d3251d2383eb360ddd603e63
  CAP-WT-task-worktrees: 5a9c5159d231ce6feadbb6e1ce00c7687a1e1367
  UC-resolve-stale-activity-branches: b19fb4071f1680f2fa080aab2b6f4b7a7d22741c
title: Resolve stale activity branches
---

# Resolve stale activity branches

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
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
  For example, `uv run devkit worktree start plan-login --existing-branch origin/plan-login --unit docs/proposals/PROP-login`
  attaches the fetched branch. If `WORKTREE_BRANCH_OUT_OF_SYNC` appears, inspect both histories and reconcile
  them before retrying.
- **Keep.** Leave the branch in place. Subsequent checks can flag it again.
- **Discard.** Confirm the branch and the remote copies to remove. For Development of a proposal still accepted
  on the base, record the decision to supersede or abandon it there first. Close the open PR and remove the
  authorized remote copies separately. If a local branch remains, use
  `uv run devkit worktree finish plan-login --discard` from the base. This deletes unmerged work.

For `WORKTREE_DIRTY`, decide how to preserve the changes first. For `WORKTREE_LOCKED`, obtain permission to
unlock. For `WORKTREE_BASE_ON_BRANCH`, switch back to the recorded base. After a successful local discard,
look for `merged=no discarded=yes`.

## Sources

- [UC-resolve-stale-activity-branches](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/delivery/UC-resolve-stale-activity-branches.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/worktree/CAP-WT-task-worktrees.md)
- [CAP-GOV-evaluation-lifecycle](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md)
