---
name: spec-delegate
description: Delegates one isolated task to a spec support role (Scout, Challenger, Code Reviewer, Reconcile Reviewer, UX Reviewer, Triage, Decomposer), an implementer or an orchestrated-mode worker. Use when spawning a reviewer, scout or worker, or sending a task to a subagent.
---

# spec-delegate: Support Role Invocation

Hand one isolated task to a support role (`scout`, `challenger`, `code-reviewer`, `reconcile-reviewer`, `ux-reviewer`, `triage`, `decomposer`) or, in `orchestrated` mode, a worker (`planning-worker`, `development-worker`). A role's result is an opinion with evidence; completion rests on the agreed AC, checks, final diff and reconciliation.

Before you delegate, read `.devkit/managed/essential/orchestration.md` as your base stance. This skill's sequencing, scope and delegation rules bind over it where they differ.

Route by what you delegate:

- Support role or worker: follow the Procedure below; its snapshot steps cover support roles, its committed-range steps workers.
- Writing leaf: follow [waves within one activity](../spec-orchestrate/references/waves.md) and send an `implementer` brief from [payload](references/payload.md). Collect its factual return and verify actual edits after all writers stop.
- Recurring lifecycle execution in `orchestrated` mode: use `git-operator` through [dispatch](../spec-orchestrate/references/git-operator-dispatch.md), with its per-job authority and effect checks. It returns a message, not an envelope, and the support-role snapshot check does not cover its expressly authorized guarded lifecycle effects.

## Constraints

- Resolve the role first. `[DELEGATE: ... contract=<path> subagent=<name>]` names a role file and the subagent that carries it; without `subagent=`, `contract=` is the role's own subagent contract. Without a `[DELEGATE]` line, the role file is `.devkit/managed/spec/roles/<role>.md`, or its override under `.devkit/overrides/spec/roles/`, when one exists; otherwise the role is a spec subagent of that name.
- Read the subagent's contract frontmatter first: `x-git-actions` and `hosts.<host>.status` decide how you call the role. For a role file, read them from the contract of the subagent it names (the `Role contract:` line of that subagent's projection), spawn that subagent and pass the role file's absolute path with the per-call payload.
- Fill `allowed_boundaries` with the task's initial declared paths and explicit denies; validate Development Tier B evidence by [worker](references/worker.md). The post-run diff, not the prompt, checks admitted scope.
- A support role never touches the index or HEAD; a worker commits only on its activity branch.
- Zero findings is a valid result.
- A `session` task's role returns a message: no envelope, no worker. A Backlog role (`triage`, `decomposer`) also returns a message: no envelope; the Backlog commit body names the role used.
- `moonshot` takes no role file, no paths and no envelope: its return is designs and ideas, not findings. In proposal Planning at `medium` or `high` effort, spawn it on your own judgment when the direction is open and always on the user's request, then brief it and record its return as the `spec` skill's `references/planning.md` directs; if the host lacks `moonshot` or marks it `unsupported`, name that in the turn's `worker` summary. Elsewhere, spawn it only when the user asks, brief it with only the user's goal, success outcomes, hard invariants and settled constraints, and return its designs and ideas to the user as a message; if the host lacks it, tell the user. Never substitute it in the main session.

## Procedure

1. **Choose the route** from the stage's `isolation` (`[DELEGATE: ... isolation=none|preferred|required ...]`) and the host status; when the workflow uses an envelope, record the route in its `assumptions`:
   - For `required` isolation, if the host is `unsupported` or lacks a fresh context, stop with `needs_input`.
   - Otherwise, for `unsupported` or for `preferred` without a fresh context, substitute in the main session and follow the role file or contract body yourself, except `moonshot` (Constraints).
   - In all other cases (`native`, `emulated` or `unverified`), spawn an isolated subagent per [hosts](references/hosts.md) with a fresh context where supported. For emulated or unverified isolation, say so in the call.
2. Before briefing a worker, identify the [last accepted head](references/worker.md#the-last-accepted-head) after any required branch refresh.
   Build the payload per [payload](references/payload.md) and record the head SHA you passed. Give a projected role only the payload, with the actual change and intent. For a support role, also record this snapshot (it covers tracked edits and untracked files, so a write to an already-modified file shows too):

   ```bash
   index="$(git rev-parse --git-path devkit-delegate.index)"
   GIT_INDEX_FILE="$index" git read-tree HEAD && GIT_INDEX_FILE="$index" git add -A && GIT_INDEX_FILE="$index" git write-tree
   ```

   The temporary index lives in the Git directory; the real index and `git status` stay unchanged. For concurrent
   lens leaves of one pass, take this snapshot once before the first dispatch, then write nothing in the activity
   worktree until every leaf has returned or its termination is confirmed.
3. **Validate the return**: `status` is `completed | needs_input | failed`, and each finding has `evidence` and `failure_condition`. A `failed` result or a stale `diff_scope` is not evidence; re-invoke only after the input or cause changed.
4. **Check the diff**: a support role leaves HEAD unchanged, and `git diff --name-only <before> <after>` between the snapshots taken before and after the run lists nothing, except a Scout's agreed `materials/` path. For a worker, validate the committed range per [worker](references/worker.md). On a path outside the admitted scope (including validated Development extensions), report and revert it (block a worker's range instead) and discard earlier check results.
   - For a lens batch, take one snapshot after every leaf stops and require an unchanged HEAD and an empty comparison of the two; a nonempty one fails the whole batch, since read-only leaves admit no writes to attribute. A leaf whose termination cannot be confirmed fails the batch too.
   - A rerun of a missing lens takes its own snapshot pair, and its first snapshot must equal the batch's first; otherwise rerun the whole pass ([lens fan-out](../spec/references/lens-fan-out.md)).
5. **Fold back**:
   - For a Unit, record a read-only role's return with `devkit workflow envelope new --unit <dir> --kind scout|challenger|reconcile-check --stage <stage> ...` (`envelope review` for a review), then run `devkit workflow envelope check --unit <dir>`; flags and closing a round: the `spec` skill's `references/envelope.md`, Where envelopes live. A proposal spike's unit is `docs/proposals/PROP-<slug>`.
   - Scout or Challenger: put the comparison and recommendation into the proposal bundle; keep `unverified_areas` visible for `plan-accept`.
   - Code Reviewer: fix the findings and re-verify only the changed part.
   - Reconcile Reviewer: fix each finding (a contract mismatch in code, never by waiver), then complete `reconcile.md` per `spec-sync`.
   - Triage or Decomposer: verify the return and apply only what the user decides, per the `spec` skill's `references/backlog.md` (Backlog roles).
   - At the owning workflow's commit step, commit as the Developer, staging only the task's agreed paths.

## Completion

- The actual diff (a worker: its committed range) stayed inside `allowed_boundaries`, and no failed or stale result served as evidence.
- For a spec Unit, `devkit workflow envelope check --unit <dir>` lists the new envelope.
