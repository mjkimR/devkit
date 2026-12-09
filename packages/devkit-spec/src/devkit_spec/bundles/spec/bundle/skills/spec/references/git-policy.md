# Git policy levels

Read this before a task's first edit and before any Git action, once `devkit spec policy` printed the `[GIT_POLICY: worktree= pull_request= delete_branch= setup=]` line.

## Worktree (`direct` mode only)

- `worktree=required`: every `spec` and `proposal` activity runs in its own worktree from creation to cleanup ([worktree](worktree.md)); `session` depth never needs one.
- `worktree=auto`: use a worktree when the checkout holds changes unrelated to the task, another task is in flight in it, or the user asks; otherwise start the activity branch in this checkout with `devkit worktree start <branch> --no-worktree` ([branches](branches.md) §2).
- With `--no-worktree`, the branch switch applies to every session using that directory, and another session can commit to the task branch; the direct user coordinates shared sessions.

## Integration path

- `pull_request=required`: every task, `session` included, integrates through a PR.
- `pull_request=auto`: use a PR when the task needs platform review or CI, the base refuses direct pushes, or the user asks; otherwise merge locally. The path does not decide the worktree.

## Branch cleanup

- `delete_branch=yes`: after a confirmed merge and under existing deletion authority (including shared base `dev-integration=auto` through `devkit integration integrate`), `devkit worktree finish` deletes the merged task branch with `git branch -d`; report a branch it could not delete. `delete_branch=no` keeps it.
- This policy never deletes remote branches; an unmerged branch goes only through a [close](depth-and-close.md).

## Deviations

- Report each `auto` choice and its reason in the final change report's assumptions.
- A request that names the checkout or the integration path overrides the policy for that task; report it as a user request.
- An action the policy requires that is unavailable is a blocker; never downgrade silently.
