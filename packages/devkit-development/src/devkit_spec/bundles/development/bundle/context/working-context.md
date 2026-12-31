# Recover an assignment

1. After context loss, reload `uv run devkit get-context development`.
   Even without a hook or remembered assignment, check for work. This includes a native child or unsupported host.
   Without a read grant, skip notes and recover the brief alone.
   If the thread is shared or uncertain, skip both reads and follow “Report a shared thread”.
   With a read grant and a distinct thread, run `uv run devkit context refresh` without input in the bound checkout
   before reconstructing the task.
   A hook assigns no work. Use `request` to locate original evidence in the conversation, handoff or project records.
   On `CONTEXT_UNVERIFIED` (exit 2), expect no private data and recover the brief independently.
2. Before acting, reload the required approach and role guidance.
   As a delegate, ask the Host to confirm or reissue the brief.
   As Host, check the live request against the original conversation and surviving evidence.
   If neither survives, request confirmation and hold the work until the original task evidence is recovered.
3. Independently match the project, live request, source worktree, active ownership and assignment to the original
   task and all its evidence. Keep its approach and origin through default changes.
   Follow “Verify continuation” below. If evidence is missing or conflicting, hold dependent actions and report the gap.
   Never restart intake.
4. Check the latest user instruction and rationale before using any saved next action or returned report.
   Hold a conflicting late report and send the correction to each affected agent through its authorized channel.
   A checkpoint updates only its own assignment.

Keep notes optional in both approaches. Use the ordinary handoff and repeat investigation where needed.
Loading guidance, refreshing or skipping notes selects no task and creates no workflow record or approval.
Treat a note or receipt as a hint. It proves no authority, ownership, completion or permission to retry.

## Verify continuation

1. At bind time, use a short, stable `request` locator shared by the task's assignments.
   For example, use `handoff/build-7` for the existing handoff entry for that request.
   Keep the original `task` at its independent source. No second record needs to track each checkpoint.
2. On return, open that source within your read scope.
   Recover the unchanged ID, approach and origin there, even if the note lists all three.
   Build the continuation with every attributable task object and the actual state.
   If you lack access, request the evidence from the Host or user.
   Within your permissions, check continuation for the recovered approach below.
   If a delegate cannot run that check, have the Host verify it before resuming.
3. For SDD, match the original session or handoff to the live request and any Unit and workflow records.
   A proposal or spec alone proves no assignment.
   Require the same active task from `uv run devkit spec policy --task-context JSON` per the `spec` skill.
4. For Adaptive, match the session or handoff to `In flight` in `.devkit/adaptive-dev.md` where available.
   Follow the `adaptive-dev` skill's `references/current-context.md` resume checks, including any published owner.
   Send the continuation on stdin to `uv run devkit config task-approach` and require the same active task.

## Recheck affected work

1. As Host, at the next opportunity you control, compare the change with active briefs and retained conclusions.
   Include every assignment for a task-wide change. Continue independent work.
2. Send each affected delegate the current scoped direction, reason, completion and next check through its authorized channel.
   For uncertain scope or delivery, hold affected dispatch and use until clarified.
   Neither a message nor a saved note proves receipt or cancellation.
   Carry unresolved holds in the ordinary handoff if interrupted between assignments.
3. As delegate, before the next affected action, confirm the current brief and reconcile intervening edits and external effects.
   Report uncertain effects to the Host. Check already running actions before retrying.
4. Before relying on any result, check the work that produced it against the latest instruction.
   Check late messages and recorded returns alike, even after a successful refresh.
   Keep the source, scope, assumptions and open checks with conclusions worth retaining in the permitted handoff.
5. If a premise changes, flag dependent conclusions and downstream actions as uncertain before presenting or handing them off.
   Recheck the source or repeat only what needs fresh evidence, even for a closed investigation.
   For example, after publication permission is withdrawn, hold release readiness and publication.
   Keep a local test result verified against the same source.
6. In Adaptive, choose how to meet these outcomes within the original permissions and checks.

## Inspect your reminders

1. Check the current direction, next check and unresolved decisions.
   For more than five matches follow the next page with `--offset N`.
2. Filter with `uv run devkit context refresh --tag research` or `uv run devkit context refresh search` by name.
   For duplicate names add `--task-id` from the overview.
3. For truncated fields or private progress request `--detail` on one match.
   For a clipped name, repeat the same filters with `--detail --offset N` using its zero-based position.
   Use `--evidence` for detail with links. Check the returned identity again. Inspection selects no write target.
4. Use the confirmed read below for an older binding until verified replacement.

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
  "project":"/work/app/.git", "worktree":"/work/parser", "request":"handoff/build-7",
  "assignment":"parser", "caller":"writer-thread", "role":"writer", "scope":"src/parser/",
  "confirmed":true
}
```

4. On exit 0, compare the brief, constraints, correction, open questions and next check to current evidence.
   Add `--evidence` only for needed links. Keep the returned generation and revision for an intended update.
5. On `CONTEXT_UNVERIFIED`, missing access or `CONTEXT_UNAVAILABLE`, use the independently verified brief alone.
   Never search other notes, widen access or create another store.

## Start or update optional notes

1. For a long task or first delegation, decide whether a local reminder would help.
   As authorized Host, send the brief first. If using notes, bind early in each permitted checkout.
   Check the Host's shell ID and compare each child's distinct caller with the Host and siblings.
   Use the spawn ID only where it identifies that child's shell. Otherwise obtain the ID from its early handoff.
   Without a distinct caller or read grant, keep the brief alone. Exclude brief-only designers.
   If the batch forbids writes, use briefs alone until all readers finish and the comparison passes.
2. For `uv run devkit context bind`, use the example's five common fields (`task_context`, `project`, `worktree`,
   `request`, `assignment`) plus `host` (observed Host thread), `authorized: true`, `caller`, `role`, `scope`,
   `name`, `completion` and `brief`. Give each child a separate assignment with role `reader` or `writer`.
   Use assignment `host` for the main Host note and separate keys for other Host work, all with role `host`.
   Give each Host note a unique name within the task. Add optional `tags` as distinct nonblank strings.
   Send only the assigned caller its scoped receipt. A new binding enables recovery without extra setup.
3. As Host or permitted writer, checkpoint explicitly when useful before delegation, a pause or a change of direction.
   A reader never checkpoints. Keep the current decision and rationale at their source where authorized.
   For `uv run devkit context checkpoint`, adapt this input to the verified assignment and last observed version.
   Only for checkpoint, omit `project`, `worktree` and `caller` to use Git and the current thread.
   Omit `role` and `scope` to use the binding for that generation. Supplied values must match.
   Keep the returned generation and revision for the next update.

```sh
uv run devkit context checkpoint --format json <<'JSON'
{
  "task_context": {"mode":"continue","task_id":"build-7","state":"active",
                   "evidence":[{"task_id":"build-7","approach":"sdd","origin":"default"}]},
  "request":"handoff/build-7", "assignment":"parser", "confirmed":true,
  "generation":"d5f20aa8-eda1-4e45-9018-fd0becc2da72", "revision":0,
  "changes":{"instruction":"Leave the index alone","rationale":"User is staging separately",
             "next_action":"Inspect the unstaged diff"}
}
JSON
```

4. In `changes`, use `progress`, `pending`, `next_action` and `evidence` (an array of links) as needed.
   Keep outstanding assignment summaries in the Host's `outstanding` field only.
   To resolve one item set `pending` or `outstanding` to JSON `null` and omit unchanged fields.
   On a correction, include instruction, rationale and next action in the same update.
   Restate any open `pending` question in that checkpoint. An instruction clears it if omitted.
   If the Host has `outstanding` work, carry it forward explicitly or clear it with `null` when resolved.
   Omitting it on an instruction fails with `ARGUMENT_INVALID`.
   On `completion_status=reconfirm`, verify the completion criterion at the original source before acting.
5. On `CONTEXT_STALE`, confirm again and review the current result before deciding what still applies.
   Never retry a stale change blindly or recreate a missing binding with a checkpoint.

## Correct one live brief

1. As the binding Host, optionally update one live reader or writer in its bound checkout.
   Keep a read-only batch free of writes. Use the verified brief alone if access or identity is missing.
   For changed access, follow the stop and replacement steps below.
2. After independently checking the assignment, run `uv run devkit context correct --preview --format json`
   with the five common fields, `host`, `authorized: true` and the exact child `caller`, `role` and `scope`.
   Expect only `generation` and `revision`. No stop is required.
3. Run `uv run devkit context correct` with the same input plus the observed pair and a complete
   `correction` including all still applicable constraints, for example
   `{"instruction":"Review only the diff","rationale":"Permission withdrawn","completion":"Report risks","next_action":"Check changed files"}`.
   On `CONTEXT_STALE`, recheck the current direction and version before retrying.
4. On refresh, treat `direction_source=host` as the latest saved Host direction.
   Verify it independently before acting. Treat private progress as unverified even after a newer checkpoint.
   While it controls, a writer checkpoint with `next_action` fails with `ARGUMENT_INVALID` (exit 2).
   Save progress separately and report a needed change to the Host.

## Report a shared thread

1. If two actors report one ID in a checkout, withhold the child's grant before any lookup.
   Silent reuse of `CODEX_THREAD_ID` is undetectable. Keep briefs alone if distinct identity is uncertain.
2. If that ID already has access there, as the binding Host run `uv run devkit context bind` with the five
   common fields, `host`, `authorized: true`, affected `caller`, current `generation`, `revision` and `shared: true`.
   For a lost version use the stop and preview procedure below first.
3. Expect both reads for that ID to stop across that checkout until its last binding is withdrawn.
   If verification or reporting fails, stop using that route. Reissue briefs until verified replacement on distinct threads.

## Close one investigation

1. As Host, stop activity on that assignment and check each delegate's stop and authorized report.
2. Preserve applicable conclusions, scope, rationale, source assignment and version, open checks and evidence links
   in a permitted parent checkpoint or ordinary handoff. Reread the destination.
3. Keep the assignment open for missing evidence or running work. Retire stopped children individually,
   then the investigation by its exact task and assignment. Continue other assignments separately.
4. After interruption, compare retained sources with each remaining binding before continuing.

## Interruptions, with or without notes

1. As Host, verify the original task, request, source, actor and published owner where applicable before reconnecting.
   Reconcile any surviving checkpoint with Git history, index, dirty and untracked files, actual contents,
   workflow records and receipts for external effects. Preserve foreign changes and unfinished work.
2. Reuse a verified result. Report missing edits and uncertain effects and hold unsafe retries until reconciled.
   For example, if an unmerged file is absent, locate and verify the source before rerunning its test.
3. Before replacing or retiring an assignment, independently confirm the previous caller has stopped and
   recheck ownership and authorization. For your own Host note, verify that activity on that assignment has stopped.
   For a delegate still running or whose status is unknown, stop that change.
4. As authorized Host, to recover a lost version run `uv run devkit context bind --replace --preview` or
   `uv run devkit context retire --preview` with the five common fields, `host`, `authorized: true`,
   `previous_caller` and `stopped: true`. Expect only generation and revision.
5. To apply, omit `--preview` and add the observed pair. For replacement add the new bind fields and pass the new
   receipt to that caller. Only unchanged role and scope retain progress. Otherwise supply a fresh approved brief.
   On `CONTEXT_STALE`, repeat the checks and preview before another attempt.
6. With unchanged access, keep the corrected brief and completion.
   To change them, verify the latest direction and supply a full `correction` matching both in the replacement.

## Before worktree removal

1. Before cleanup or integration that can remove the checkout, stop affected assignments while task evidence is active.
   Follow “Close one investigation” to preserve only applicable conclusions and open checks in an authorized
   destination that survives removal. Reread it before retirement.
2. As authorized Host, retire each stopped binding in its original checkout using “Interruptions, with or without notes”.
   Require `retired` to be true from `uv run devkit context retire --format json` before removal.
   On missing proof or a stale version hold cleanup and recheck.
   Without notes use the ordinary handoff. In a fresh clone recover only from the authorized handoff and live evidence.
3. For an already removed checkout or a malformed store, stop using notes and report the error code privately.
   Never recreate the checkout to claim a binding. Use the verified brief while recovery is pending.
4. Only with explicit authorization and all users of this repository's store offline, have its owner preserve
   a private backup of the common Git directory's `devkit-context` store, including all sharing holds.
   Verify the backup. Quarantine only an independently identified orphan or corrupt record outside the store.
   Preserve unrelated records and holds. If identity, safety or hold coverage is uncertain, leave the store
   untouched and keep notes offline. Never print private contents or paths.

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
