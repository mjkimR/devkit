---
sources:
  CAP-DLV-project-policy: 9c1376afd7ba1e0e48731c1b3dc36ab5699bc3e9
  CAP-INT-mcp-services: 44f0843cee5cf6b14f2af083b7f233643e230310
  CAP-WT-task-worktrees: 2246e03c5b6c0130bc0eb6323a2233b88adae35e
title: Worktree
---

# Worktree

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

A task worktree gives one activity its own checkout. Planning uses `plan-<slug>` and Development uses
`dev-<slug>`. For example, if the base is `/src/app`, the following command creates
`/src/app-wt-dev-login` at the base HEAD. Uncommitted base changes stay where they are.

```sh
uv run devkit worktree start dev-login
```

## Start from the base checkout

For an identified SDD task, run `uv run devkit spec policy --task-context "$context"` with its verified
continuation JSON in `context`. Read `[TASK_APPROACH]` for the task and `[DEVELOPMENT_APPROACH]` for the
project default. In direct mode, `worktree=required` isolates each spec and proposal
activity. A session can still use the current checkout. Orchestrated workers run in separate worktrees.

A fresh worktree receives a copy of the base's optional `.devkit/config.local.toml` before the configured
`[worktree] setup` command runs. With an installation receipt, `devkit sync --locked` then restores managed files.
If copying fails, `WORKTREE_LOCAL_CONFIG_COPY_FAILED` leaves the checkout in place. Copy the file as directed
before running setup and sync there. Later edits to either copy stay local.

Use the path printed by `start`. A plain start refuses an existing branch. To continue it, follow
[Resolve stale activity branches](../journeys/resolve-stale-activity-branches.md).
When policy allows `--no-worktree`, it switches the current checkout and carries its changes.
Coordinate with everyone using that directory and return to the original branch before integration.

## Inspect and finish

Run `uv run devkit worktree status` from any checkout. It shows local worktrees, their branch, merge and
dirty state, and unmerged local branches without a checkout. The command leaves Git unchanged.

[Integration](integration.md) normally handles both landing and cleanup. For a clean linked worktree already
merged into the base, run `uv run devkit worktree finish dev-login` from the base if cleanup remains.
By default this removes the worktree and deletes its merged local branch. Set `[worktree] delete_branch = false`
to retain the branch. A squash or rebase merge can still produce `WORKTREE_UNMERGED` because the original tip
is outside the base history. Inspect the result and obtain a decision before discarding anything.

An [isolated command](../journeys/execute-an-isolated-command.md) uses a detached checkout pinned to a commit.
Use its execution ID for cleanup. It has no activity branch to finish.

## Sources

- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/integration/CAP-INT-mcp-services.md)
