# Recover an assignment

1. After context loss, reload `uv run devkit get-context development` and the required approach and role guidance.
2. Before acting, recover the current brief from the handoff. As a delegate, ask the Host to confirm or reissue it.
   If using notes and you forgot the assignment, try `uv run devkit context refresh` without input.
   Expect `CONTEXT_UNVERIFIED` (exit 2) and no private data. Use the confirmation below or the brief alone.
3. Independently match the project, live request, source worktree, active ownership and assignment to the original
   task and all its evidence. Keep its approach and origin through default changes.
   If evidence is missing or conflicting, hold dependent actions and report the gap. Never restart intake.
4. Check the latest user instruction and rationale before using any saved next action or returned report.
   Hold a conflicting late report and send the correction to each affected agent through its authorized channel.
   A checkpoint updates only its own assignment.

Keep notes optional in both approaches. Use the ordinary handoff and repeat investigation where needed.
Loading guidance, refreshing or skipping notes selects no task and creates no workflow record or approval.
Treat a note or receipt as a hint. It proves no authority, ownership, completion or permission to retry.

## Confirm a read

1. Where the brief and sandbox allow access, check the caller's observed `CODEX_THREAD_ID` against the independently
   confirmed assignment. Require a distinct caller and, for a delegate, current Host confirmation.
   Never infer an assignment from a thread alone, inherited identity, shared session, name, branch or old receipt.
2. Run explicit commands in the bound checkout with one UTF-8 JSON object on stdin.
   Use canonical absolute paths from `git rev-parse --path-format=absolute --git-common-dir` for `project`
   and `git rev-parse --show-toplevel` for `worktree`. Use the stable request reference and assignment key.
   Send the original active continuation with every attributable reference in `task_context`.
   Keep secrets, personal data and transcripts out of inputs and logs.
3. For `uv run devkit context refresh --confirm --format json`, adapt this example to the verified caller,
   role and exact scope. No name or receipt is needed.

```json
{
  "task_context": {"mode":"continue","task_id":"build-7","state":"active",
                   "evidence":[{"task_id":"build-7","approach":"sdd","origin":"default"}]},
  "project":"/work/app/.git", "worktree":"/work/parser", "request":"build-7-request",
  "assignment":"parser", "caller":"writer-thread", "role":"writer", "scope":"src/parser/",
  "confirmed":true
}
```

4. On exit 0, compare the brief, constraints, correction, open questions and next check to current evidence.
   Add `--evidence` only for needed links. Keep the returned generation and revision for an intended update.
5. On `CONTEXT_UNVERIFIED`, missing access or `CONTEXT_UNAVAILABLE`, use the independently verified brief alone.
   Never search other notes, widen access or create another store.

## Start or update optional notes

1. As authorized Host, send the brief first. Bind a child only after it reports its distinct caller through the
   handoff. Without that exchange or a read grant, keep the brief alone. Exclude brief-only designers.
   If the batch forbids writes, use briefs alone until all readers finish and the comparison passes.
2. For `uv run devkit context bind`, use the example's five common fields (`task_context`, `project`, `worktree`,
   `request`, `assignment`) plus `host` (observed Host thread), `authorized: true`, `caller`, `role`, `scope`,
   `name`, `completion` and `brief`. Give each child a separate assignment with role `reader` or `writer`.
   Reserve assignment and role `host` for the Host's own thread. Send only the assigned caller its scoped receipt.
3. As Host or permitted writer, checkpoint explicitly when useful before delegation, a pause or a change of direction.
   A reader never checkpoints. Keep the current decision and rationale at their source where authorized.
   For `uv run devkit context checkpoint`, add the last observed `generation`, integer `revision` and nonempty
   `changes` to the confirmed read input. Keep the returned version for the next update.
4. In `changes`, use `progress`, `pending`, `next_action` and `evidence` (an array of links) as needed.
   Keep outstanding assignment summaries in the Host's `outstanding` field only.
   On a correction, replace the obsolete action with its verification step in the same update, for example
   `{"instruction":"Leave the index alone","rationale":"User is staging separately","next_action":"Inspect the unstaged diff"}`.
5. On `CONTEXT_STALE`, confirm again and review the current result before deciding what still applies.
   Never retry a stale change blindly or recreate a missing binding with a checkpoint.

## Interruptions, with or without notes

1. As Host, verify the original task, request, source, actor and published owner where applicable before reconnecting.
   Reconcile any surviving checkpoint with Git history, index, dirty and untracked files, actual contents,
   workflow records and receipts for external effects. Preserve foreign changes and unfinished work.
2. Reuse a verified result. Report missing edits and uncertain effects and hold unsafe retries until reconciled.
   For example, if an unmerged file is absent, locate and verify the source before rerunning its test.
3. Before replacing or retiring an assignment, independently confirm the previous caller has stopped and
   recheck ownership and authorization. If the actor is still running or its status is unknown, stop that change.
4. As authorized Host, to recover a lost version run `uv run devkit context bind --replace --preview` or
   `uv run devkit context retire --preview` with the five common fields, `host`, `authorized: true`,
   `previous_caller` and `stopped: true`. Expect only generation and revision.
5. To apply, omit `--preview` and add the observed pair. For replacement add the new bind fields and pass the new
   receipt to that caller. Only unchanged role and scope retain progress. Otherwise supply a fresh approved brief.
   On `CONTEXT_STALE`, repeat the checks and preview before another attempt.

## Hand off without depending on notes

1. Within the existing handoff, preserve the original task, project, request, source revision and worktree,
   ownership, dirty or unmerged work, latest constraints, decisions and source links, open issues, next authorized
   action and how to run and verify it. Return facts outside your write scope to the responsible agent.
2. For an SDD Unit, use the proposal or spec, existing records and handoff. For an SDD session, carry the evidence
   in the ordinary handoff without creating a Unit.
3. In Adaptive, update `.devkit/adaptive-dev.md` on pause, handoff, failure with unfinished work and any landing
   that changes what a later session needs. Follow the `adaptive-dev` skill's `references/current-context.md`.
   The Host may delegate the update to one writer. Reread immediately before writing and preserve unrelated entries.
   Keep the Host's discretion over delegation, checks and notes within required project verification.
4. For an Adaptive batch sequence, keep one pointer in `In flight` and resume from current context and Git.
   Keep sequence notes only in the Host's ignored scratchpad under `.devkit/transient/adaptive/` per
   `references/batch-sequence.md`. Never checkpoint or commit them. No command reads them. Only the user removes them.
5. Verify the destination holds the needed facts and accessible links before the authorized Host retires that
   assignment's disposable note at completion. Flag unavailable sources and hold dependent actions.
