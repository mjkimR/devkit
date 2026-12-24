# Check tiers

Verification has four tiers: task, batch, gate and landing. A batch is the set of tasks that land together; its size is your judgment, and one batch per session is valid. No tier has a pre-declared red: the only red landing is the user-authorized base failure below.

For a sequence (`batch-sequence.md`), run these tiers unchanged. Include the sequence's success outcomes from the sequence base in the last batch's `reviewer` pass.

## Task tier

When a writing task returns, check its result in the writer's checkout before it joins the batch.
For writers that share a [worktree](delegation.md#worktrees), run it once all of them have stopped, and finish every audit before you commit or clear any.

1. Run `uv run devkit adaptive boundary audit --task <id>`.
2. Run every check `uv run devkit adaptive plan --tier task --task <id>` lists, with the environment it prints.
3. Run `uv run devkit rules check <path>...` on the task's changed documents.
4. If any step fails, return the task for bounded repair with the reproducing evidence and rerun the task tier on its return. A task that is not repaired never joins the batch.

For competing trials, run this tier on every writing return, including a stopped or losing trial.
After checks and any repair, return to collection in [competing trials](competing-trials.md) before integrating or dropping any result.
Otherwise integrate the passing task into the batch.
On integration or drop, run `uv run devkit adaptive boundary clear --task <id>`.

## Batch tier

When a batch is complete, run on the combined tree, before landing, in this order:

1. Run the project's complete verification and every check listed by `uv run devkit adaptive plan --tier batch --base <batch base>`.
   Count a listed check toward project verification only for the work it covers.
   If the plan warns `ADAPTIVE_PROJECT_CHECK_MISSING`, run the project's complete verification yourself and report that no batch check names it.
2. One independent `reviewer` pass over the combined diff from the batch base, with the overlays the batch plan lists.
3. Dispatch the document step as a `documenter` task under its own `boundary snapshot` with the batch plan's document targets and uncovered paths.
4. Perform the current-context update as the Host.
5. `uv run devkit rules check <path>...` on the changed documents, any project-defined document checks and `uv run devkit adaptive context check`.
6. Landing, through the project's authorized route.

## Green landing and repair

- A batch lands only green. Record the exact checked commit, commands, outcomes and unreached scope; never infer a combined pass from task passes.
- For a current-context defect, only the Host edits the record. Keep any read-only help limited to evidence or a draft, with no writer snapshot or task tier for that helper.
- If a batch step fails, keep the bounded repair task scoped to the failure under a new `boundary snapshot`. Dispatch only the work a writer may perform. Keep Host-only repairs with the Host.
  Use the causing task's paths or the paths needed for repair. Run the task tier on the writer's return and apply the no-progress guidance.
- After a repair that changes non-document paths, rerun the batch tier from step 1. After a repair confined to documents or the current-context record, rerun only the step 5 document checks and `context check` among completed checks. Complete any outstanding batch steps in order before landing.
- If the failure also reproduces on the batch base, stop and ask the user: either the user authorizes landing with the failure recorded under "Open questions and limitations" in current context, or you dispatch a base-repair task first.

## Gate tier

Run a named gate only when a route or your judgment calls for it, never per task: dispatch the roles and run the checks `uv run devkit adaptive plan --tier gate:<name> --paths <path>...` lists, and report its outcome like any check.

## Landing tier

After authorized landing, synchronize dependencies and run the project's existing post-landing verification on the landed target in a fresh process. Record the checked source and outcome.

## Failure and interruption

1. Stop or collect running roles before releasing ownership; record retained commits, dirty paths, active owners and the next action.
2. Preserve active, dirty or unmerged worktrees until their results are retained or removal has separate authority; a checkpoint does not require passing checks.
3. Take a failure checkpoint in current context and cross-check it with `uv run devkit adaptive boundary list`.

Completion requires collected roles, checked actual paths, source-specific check results and a current-context checkpoint when resume facts changed.
