---
name: spec-integrate
description: Integrates a verified spec branch into its target (merge, land) and verifies the landed result before delivery is reported complete. Use at the `integrate` stage, or when asked to merge, land or integrate a verified branch under `dev-integration` approval.
---

# spec-integrate: Integration

Prepare the branch, present the exact integration effects, then invoke the CLI after Host-carried `dev-integration` approval.
Authority and `--given dev-integration`: the `spec` skill's [completion policy](../spec/references/completion.md#policy). Worktree cleanup and finish codes: its [worktree procedure](../spec/references/worktree.md) §3.

## Constraints

- Start only when review and fixes are complete, the checks passed, `reconcile.md` is `resolved` and the spec `completed`.
- Change only what integration needs: conflict resolution, the fixes it requires and the docs reflection the change requires. No new features, refactors, lowered AC or new policy; no `--no-verify`, `git add .` or force operations.
- Do not restart code review; re-verify only what conflict resolution and docs reflection changed.

In `orchestrated` mode, the Host, directly or through its implementer, keeps source preparation (steps 1-4), the
checks, the approval and acceptance of the result. Dispatch only the step 5 work to the reusable `git-operator`: the
read-only preparation and the integration the Host already authorized
([dispatch](../spec-orchestrate/references/git-operator-dispatch.md)). The operator reads
[operating procedures](../spec-orchestrate/references/git-operator-operations.md); normal integration includes
cleanup, so dispatch no redundant cleanup. In direct mode, run every step below yourself.

## Procedure

Steps 1 to 4 run in the task worktree. Local preparation merges a conflict-free moved base itself without content checks, so step 1 runs only after a Git refusal. A conflict confined to registered generated files does not refuse: the result keeps each artifact's seed side and discloses it in `generated` (`INTEGRATION_GENERATED_SEEDED`).

1. Merge the base into the task branch only to resolve what the CLI reports: `WORKTREE_MERGE_CONFLICT` or `WORKTREE_MERGE_NOT_FF` under `merge = "ff-only"` or on the PR route. Merge, never rebase, by "Base merge after a Git refusal" in [recovery](references/recovery.md). A conflict needing a design choice the agreed intent does not cover: stop and return it to the Host.
2. After such a merge, run that section's affected checks and, when bundle sources changed, its `devkit sync`. A defect beyond integration scope returns to the build stage.
3. After such a merge, re-check the `reconcile.md` targets against the merged impact; if resolution touched contracts, add targets and their docs reflection.
4. Run `devkit rules check --ci --base <base-ref>`, the repository's required branch checks and `devkit workflow envelope check --unit <dir>` using the source branch runtime. Resolve blocked records and pending questions before approval. Save the target SHA before the first merge; final affected checks use that SHA, never the target branch compared to itself.
5. Run `devkit integration prepare <branch> --route local --format json` from the retained base and present its exact scope with the verified change report, the target SHA it merges and the generated artifacts it keeps from one side (`generated`).
   Under `ask`, obtain the user's conversational OK. Under `auto`, preparation and the digest are optional.
   Before running or dispatching integration, including under `auto`, as Host follow “Before worktree removal”
   in `.devkit/managed/development/context/working-context.md` for optional notes in the Development worktree
   while task evidence is active.
   Run `devkit integration integrate <branch> --route local --expected-digest <request.digest>` with that digest.
   On a scope mismatch, prepare again and obtain a fresh decision. The digest grants no approval.
   - If prepare or integrate reports `WORKTREE_MERGE_CONFLICT` or `WORKTREE_MERGE_NOT_FF`, go back to step 1 and run steps 1-5 again.
   - PR route: `--route pull-request` in both prepare and integrate, only when `dev-integration=ask` and publication effects have separate authority. `auto` authorizes the local route only.
   - A target that moved after the presented preparation needs a fresh preparation and conversational decision, not a base merge.
   - After an unknown or partial result or a remote deletion failure, follow [recovery](references/recovery.md).
   - CLI execution revalidates source, target, policy and cleanup scope in one call; it does not authenticate the conversational decision.
6. After landing, synchronize the target environment from its landed dependency declarations using the project's setup command. Start fresh processes for subsequent commands; the old integration process never reloads landed modules. Keep unrelated target edits out of setup and repair.
7. After bundle changes land, run `devkit sync` with the synchronized runtime. Run `devkit generated check`; when it reports stale artifacts or the result disclosed `generated`, run the result's `generated.regenerate` command in the base checkout (it holds `devkit generated regen <ids>`) and commit the regenerated files. An `orchestrated` run performs this once in its batch completion step.
8. Run required final project checks against the resulting target HEAD. Use the saved premerge target SHA for affected-test selection, preserving full fallback and required frontend checks. For example: `<affected-test command> --base <saved-target-sha>`, with each project's own command.
9. If setup, imports or final checks fail, report unfinished verification and repair the target within the agreed scope, then recheck. Use direct project test commands if the devkit wrapper is broken; repair it before required rules/workflow checks can pass. Do not replay the merge or automatically roll back. If HEAD moves, inspect the additional changes and refresh checks before claiming that head passed.
10. Report Git effects, cleanup, checked HEAD, final commands and outcomes separately. `verification=pending` and exit zero prove only the reported Git effects; report delivery complete only after final verification passes.

If a retry cap the workflow sets is exceeded (its rules: `.devkit/managed/development/workflows/<workflow-id>.md`) or a tool fails, return `exception` with the cause and evidence; never open a new task to bypass the cap.

## Completion

- The merge is confirmed, generated/repair changes are committed, and required final checks pass with the landed runtime on the reported target HEAD. The result report names actual approval/policy authority and any remaining cleanup.
