# Optional notes for the Host

Keep decisions and open work in your own checkout when a long task needs a reminder.
Use the ordinary handoff independently. A note grants no authority, ownership, approval or permission to retry.
Keep secrets, personal data and transcripts out of inputs and logs.

## Check affected work with or without notes

1. When the user changes direction, at the next opportunity compare active briefs and retained conclusions.
   Include all assignments for a task-wide change. Continue independent work.
2. Send each affected delegate the current direction, reason, completion and next check through the authorized channel.
   If scope or delivery is uncertain, hold affected work and carry the hold in the handoff.
3. Before using any result, including late messages and recorded returns, check its scope, assumptions and evidence against the latest instruction.
   If a premise changes, flag dependent conclusions and actions as uncertain before reuse or handoff until rechecked.
   Preserve independently valid evidence.
4. Before retrying interrupted work, verify the original task and live ownership.
   Reconcile Git history, the index, dirty and untracked files, actual contents, workflow records and external effect receipts.
   Preserve unrelated changes and hold unsafe retries until uncertain effects are resolved.

## Recover after context loss

1. Reload `uv run devkit get-context development`.
   With read access on a distinct thread in the same checkout, run `uv run devkit context refresh` without input before reconstructing the task.
   If `CODEX_THREAD_ID` is missing, shared or uncertain, skip lookup. Silent reuse is undetectable.
   On `CONTEXT_UNVERIFIED` or `CONTEXT_UNAVAILABLE`, use the ordinary handoff and live evidence alone.
2. Check the current direction, next action, pending questions and outstanding work.
   For more than five matches page with `--offset N`. Filter by name with `uv run devkit context refresh search`,
   by `--tag research` or by `--task-id` for duplicate names.
   For truncated fields use `--detail --offset N` at the match's zero-based position with the same filters.
   Add `--evidence` for links. Inspection selects no write target.
3. Use `request` to find the original conversation or handoff.
   Before acting, independently match the live request, project, worktree, ownership and latest instruction.
   Recover the original task ID, approach and origin there. Build the continuation with every attributable task and the actual state.
   For missing or conflicting evidence, hold dependent actions and request confirmation. Never restart intake.
4. Reload the approach guidance and require the same active task.
   - For SDD, check the session or handoff and any Unit records with `uv run devkit spec policy --task-context JSON`.
   - For Adaptive, check `In flight` in `.devkit/adaptive-dev.md` and any published owner per `references/current-context.md` in the `adaptive-dev` skill.
     Send the continuation on stdin to `uv run devkit config task-approach`.

## Save a decision

1. Within your permissions, use one JSON object on stdin for explicit requests.
   Git and `CODEX_THREAD_ID` supply location and caller. Use a stable handoff locator and a separate assignment key per note.
   To confirm one verified note, including a version 1 Host note, run `uv run devkit context refresh --confirm --format json` with these common fields.

```json
{
  "task_context": {"mode":"continue","task_id":"build-7","state":"active",
                   "evidence":[{"task_id":"build-7","approach":"sdd","origin":"default"}]},
  "request":"handoff/build-7", "assignment":"review", "confirmed":true
}
```

2. For a new note on a distinct thread, run `uv run devkit context bind` with the common fields plus
   `name` (unique within the task), `brief`, `completion` and optional `tags` (distinct nonblank strings).
   Keep the returned `generation` and `revision` for the next update.
3. When useful, checkpoint explicitly with the verified task, key and current version.
   For a correction, send the instruction, rationale and next action together.
   Restate any open `pending` question or it clears. Carry forward any existing `outstanding` work or set it to `null` when resolved.
   Notify affected delegates separately. Saving a note delivers no instruction.

```sh
uv run devkit context checkpoint --format json <<'JSON'
{
  "task_context": {"mode":"continue","task_id":"build-7","state":"active",
                   "evidence":[{"task_id":"build-7","approach":"sdd","origin":"default"}]},
  "request":"handoff/build-7", "assignment":"review", "confirmed":true,
  "generation":"d5f20aa8-eda1-4e45-9018-fd0becc2da72", "revision":0,
  "changes":{"instruction":"Leave the index alone","rationale":"User is staging separately",
             "next_action":"Inspect the unstaged diff","outstanding":"Await parser review"}
}
JSON
```

4. For progress alone, change only the needed fields, including `progress`, `pending`, `outstanding` or `evidence` (links).
   On `completion_status=reconfirm`, verify completion criteria at the original source.
   On `CONTEXT_STALE`, recheck the current direction and version before retrying.
5. If you discover sharing, report it with `uv run devkit context bind` using the common fields, current version and `shared: true`.
   Stop reads and checkpoints for that identity in this checkout until all its notes are retired.

## Hand off and retire

1. In the authorized handoff, preserve the original task, request, project, worktree, ownership, source revision,
   unfinished changes, decisions, constraints, rationale, source links, open checks and next authorized action with verification steps.
   For an SDD Unit use existing records. For an SDD session keep the ordinary handoff without creating a Unit.
   For Adaptive follow `references/current-context.md` for pause, handoff, unfinished failure and landing.
   Keep batch sequence notes only in the Host's ignored scratchpad per `references/batch-sequence.md`.
2. Before retiring your own note, verify the destination preserves applicable conclusions, scope, source assignment and version.
   While task evidence is active, verify activity on that assignment has stopped.
3. In the original checkout run `uv run devkit context retire --preview` with the common fields and `stopped: true`.
   Add the returned `generation` and `revision` and run `uv run devkit context retire --format json`.
   Require `retired` to be true. On `CONTEXT_STALE`, repeat the checks and preview.
   For a missing checkout or unsafe store, stop using notes and rely on the verified handoff. Never recreate a checkout to claim a note.
