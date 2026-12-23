---
name: spec-orchestrate
description: "Orchestrated mode: delegates the Planning and Development turns of spec units to workers. Use when units can run in parallel, a unit is too large for the Host's context, or the user asks to delegate, orchestrate or run several units or proposals in parallel."
---

# spec-orchestrate: Orchestrated Mode

Use `orchestrated` mode instead of `direct` for an activity when units can run in parallel, when a unit is large enough that you keep your context for coordination, or when the user asks to delegate; preserve an explicit user preference. The mode changes no gate, policy or authority, needs no approval and is not recorded, so it can change at a worker's turn boundary.

Before you delegate, read `.devkit/managed/essential/orchestration.md` as your base stance. This skill's sequencing, scope and delegation rules bind over it where they differ.

## Units

- A unit is one activity of one slug on `plan-<slug>` or `dev-<slug>`, in its own worktree from `devkit worktree start <branch>` (`--existing-branch <branch> --unit <dir>` continues an existing branch). A `session`-depth task never becomes a unit.
- You split, keep the inline Planning of `session` and `spec` tasks (their intent agreement), validate, and own user questions, problems and integration decisions. Delegate recurring lifecycle execution to `git-operator`; workers do one Planning/Development turn.
- To run one proposal's Planning yourself while you orchestrate other units, choose `direct` mode for that activity; its `direct` records and worktree rules apply.
- Split by dependency order and independent verification, not to create approval points. Read `devkit spec scope collect` by horizon: units whose `horizon=current` evidence overlaps run sequentially, others in parallel; give each independently scheduled activity its own worktree.
  - Exclude from that overlap a path whose evidence is `observed` only for both units, that each unit's handoff commit changed, and that `git diff --name-only <handoff commit>..<unit head>` does not list: it is integration-conflict evidence for integration, never a payload write target.
  - A pair with only `future` evidence (a Planning unit's declared or candidate paths) does not serialize Planning runs. Before handing a unit off, treat its `future` evidence as `current`: hand off and integrate units whose `future` evidence overlaps sequentially.
  - Partial coverage informs both choices and never proves independence; no result grants or refuses a write.

## The loop per unit

1. **Prepare** through the reusable `git-operator` using [dispatch](references/git-operator-dispatch.md); keep the returned absolute path and prepare the unit's input.
2. **Run a turn** through `spec-delegate` with `planning-worker` or `development-worker`.
3. **Validate** the committed range through `spec-delegate`'s worker reference. A failing range is blocked, never discarded.
4. **Accept** Planning through [spec-review-proposal](../spec-review-proposal/SKILL.md), first naming any support role the effort required but no envelope shows; you run its acceptance and landing steps yourself.
   Once the landed head passes and `proposal-handoff` authority is current, dispatch its handoff step as one `handoff` job to `git-operator` by [dispatch](references/git-operator-dispatch.md), and verify the result before you start the Development worker.
5. **Integrate** Development through `spec-integrate`, one unit at a time in overlap order. Before the run's first merge, save the base branch HEAD as the batch start. Delegate only guarded execution after Host authority.

Keep one conversation line per unit: slug, activity, stage, worker state.
Read [recovery](references/recovery.md) after context loss, before returning to `direct`, on wave interruption or
a changed prerequisite, and for the final wave replay.
Only the operator reads [operating procedures](references/git-operator-operations.md) for its assigned job.

Read [waves](references/waves.md) when you orchestrate the waves of one activity.

## Asynchronous verification

For the orchestrated-mode Host after landing, read [isolated execution](references/isolated-execution.md) before launching asynchronous integrated-result verification.

## Completion

- Every unit is finished: integrated, blocked with its problem recorded, waiting for a user decision (its last `worker` envelope is `needs_input`), or continued in `direct`.
- **Batch test run**: once selected merges and in-scope repairs finish and no worker turn of the run is still running, run steps 6-9 of the `spec-integrate` skill once on the base branch HEAD, with the batch start as the saved premerge target SHA, and report tested HEAD, commands and outcomes. In its step 7, first run `devkit generated check`; when it reports stale artifacts, or an integration result reported `INTEGRATION_GENERATED_SEEDED`, run `devkit generated regen <ids>` and commit the regenerated files. Every landed unit stays pending until the combined head passes; feedback alone does not complete the batch. A run that integrated no unit runs nothing.
