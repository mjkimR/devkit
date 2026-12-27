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

- In Planning and Development, assess each handoff by its benefit, with no fixed SDD delegation depth.
  Delegate only when the assignment and role contract authorize it and host limits allow it. Use leads only on user request.
  Keep one activity owner responsible for assignments, evidence and verification.
- For SDD document discovery, search locally where permitted or, as Host or current activity worker,
  assign questions directly to Scouts without an intermediary. Keep effort rules, including no Scout in low Planning.
  For early evidence before lookup is complete, use [payload](references/payload.md#early-scout-evidence).
- Launch independent read-only Scouts together when allowed. Wait for all Scouts before writing.
  Take the snapshots below before launch and after all return. Apply the checks and records to each return.
  Require an empty diff for early evidence. Keep any materials assignment separate.
- Resolve the role first. `[DELEGATE: ... contract=<path> subagent=<name>]` names a role file and the subagent that carries it; without `subagent=`, `contract=` is the role's own subagent contract. Without a `[DELEGATE]` line, the role file is `.devkit/managed/development/roles/<role>.md`, or its override under `.devkit/overrides/development/roles/`, when one exists; otherwise the role is an SDD subagent of that name.
- Read the subagent's contract frontmatter first: `x-git-actions` and `hosts.<host>.status` decide how you call the role. For a role file, read them from the contract of the subagent it names (the `Role contract:` line of that subagent's projection), spawn that subagent and pass the role file's absolute path with the per-call payload.
- Fill `allowed_boundaries` with the task's initial declared paths and explicit denies; validate Development Tier B evidence by [worker](references/worker.md). The post-run diff, not the prompt, checks admitted scope.
- A support role never touches the index or HEAD; a worker commits only on its activity branch.
- Zero findings is a valid result.
- A `session` task's role returns a message: no envelope, no worker. A Backlog role (`triage`, `decomposer`) also returns a message: no envelope; the Backlog commit body names the role used.
- Give `moonshot-designer` no role file, paths or envelope. Never substitute it in the main session.
  Treat its return as designs and ideas, never as findings.
  In proposal Planning at `medium` or `high` effort, spawn it on your own judgment when the direction is open and always on the user's request.
  Follow the `spec` skill's `references/planning.md` for the brief and record.
  If the host lacks `moonshot-designer` or marks it `unsupported`, name that in the turn's `worker` summary.
  Elsewhere, spawn it only when the user asks.
  Follow `.devkit/managed/essential/moonshot.md` for one design call with only the user's goal, success outcomes, hard invariants and settled constraints.
  Return designs and ideas to the user as a message. If the host lacks the role, tell the user.

## Procedure

1. **Choose the route** from the stage's `isolation` (`[DELEGATE: ... isolation=none|preferred|required ...]`) and the host status; when the workflow uses an envelope, record the route in its `assumptions`:
   - For `required` isolation, if the host is `unsupported` or lacks a fresh context, stop with `needs_input`.
   - Otherwise, for `unsupported` or for `preferred` without a fresh context, substitute in the main session and follow the role file or contract body yourself, except `moonshot-designer` (Constraints).
   - In all other cases (`native`, `emulated` or `unverified`), spawn an isolated subagent per [hosts](references/hosts.md) with a fresh context where supported. For emulated or unverified isolation, say so in the call. A fresh context can still hold copied messages; follow "Brief an agent" in `.devkit/managed/development/context/settled-decisions.md` when the check must be blind.
2. Before briefing a worker, identify the [last accepted head](references/worker.md#the-last-accepted-head) after any required branch refresh.
   Build the payload per [payload](references/payload.md) and record the head SHA you passed. Give a projected role only the payload, with the actual change and intent. For a support role, run both blocks at the worktree root before dispatch and after the run. Stop if either fails.

   Record the working tree ID using a temporary index so the snapshot includes tracked edits and untracked files.

   ```bash
   index="$(git rev-parse --git-path devkit-delegate.index)" &&
   GIT_INDEX_FILE="$index" git read-tree HEAD && GIT_INDEX_FILE="$index" git add -A && GIT_INDEX_FILE="$index" git write-tree
   ```

   Record HEAD and a digest of the real index's stage records, including any existing staged edits.

   ```bash
   (
     set -eo pipefail
     unset GIT_INDEX_FILE
     git rev-parse --verify HEAD
     git ls-files --stage -z | git hash-object --stdin
   )
   ```

   For concurrent lens leaves of one pass, take this three-part snapshot once before the first dispatch, then write
   nothing in the activity worktree until every leaf has returned or its termination is confirmed.
3. **Validate the return**: `status` is `completed | needs_input | failed`, and each finding has `evidence` and `failure_condition`. A `failed` result or a stale `diff_scope` is not evidence; re-invoke only after the input or cause changed.
4. **Check the diff** before using the result.
   - For a support role, require unchanged HEAD and an identical real index digest, even for Scout.
   - Run `git diff --name-only <before> <after>` on the working tree IDs from the snapshots before and after the run.
     Require an empty list except for a Scout's agreed `materials/` path.
   - On any support snapshot mismatch outside that allowance, reject the result, report the differences and discard earlier check results. Preserve all staged and working changes, including concurrent edits.
   - For a lens batch, take one snapshot after every leaf stops. Require unchanged HEAD, an identical real index digest and an empty comparison of working trees. Any difference fails the whole batch. A leaf whose termination cannot be confirmed fails the batch too.
   - A rerun of a missing lens takes its own snapshot pair. Require its first snapshot to equal the batch's first across HEAD, real index digest and working tree ID, and both snapshots to match. Otherwise rerun the whole pass ([lens fan-out](../spec/references/lens-fan-out.md)).
   - For a worker, validate the committed range per [worker](references/worker.md). Report and block a range outside the admitted scope (including validated Development extensions) and discard earlier check results.
5. **Fold back**:
   - For a Unit, record a read-only role's return with `devkit workflow envelope new --unit <dir> --kind scout|challenger|reconcile-check --stage <stage> ...` (`envelope review` for a review), then run `devkit workflow envelope check --unit <dir>`; flags and closing a round: the `spec` skill's `references/envelope.md`, Where envelopes live. A proposal spike's unit is `docs/work/proposals/PROP-<slug>`.
   - For early evidence, reconcile coverage across returns by actor, entry and effect.
     Verify sources at the same snapshot each brief requested. Matching snapshots can include pre-existing edits.
     Before deciding, asking the user or sending a substantive brief, read the decisive originals and
     consumer exceptions yourself. Reuse verified discovery while scope, effects and sources hold.
   - For a gap, conflict or changed source, check only the affected leads again. Hold the affected choice
     and continue independent work. For unresolved Unit gaps follow “Before a Unit edit” in
     `.devkit/managed/development/context/settled-decisions.md`.
   - For proposal comparisons by Scout or Challenger: put the comparison and recommendation into the proposal bundle; keep `unverified_areas` visible for `plan-accept`.
   - Code Reviewer: fix the findings and re-verify only the changed part.
   - Reconcile Reviewer: fix each finding (a contract mismatch in code, never by waiver), then complete `reconcile.md` per `spec-sync`.
   - Triage or Decomposer: verify the return and apply only what the user decides, per the `spec` skill's `references/backlog.md` (Backlog roles).
   - At the owning workflow's commit step, commit as the Developer, staging only the task's agreed paths.

## Completion

- The actual diff (a worker: its committed range) stayed inside `allowed_boundaries`, and no failed or stale result served as evidence.
- For a spec Unit, `devkit workflow envelope check --unit <dir>` lists the new envelope.
