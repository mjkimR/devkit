# Optional notes for the Host

## Recover

Keep optional notes in a retained checkout on your distinct Codex thread.
For direct work in a temporary worktree, append `--workspace-root /absolute/retained/checkout` to each command
(`bind`, `refresh`, `checkpoint`, `retire`) after verifying that root independently.
In the retained checkout omit the flag. Delegated worktrees need no note cleanup.
Use the ordinary handoff independently. A note grants no authority, ownership, approval or permission to retry.
Keep secrets, personal data and transcripts out of inputs and logs.

1. Reload `uv run devkit get-context development`.
   With read access on a distinct thread in the same checkout, run `uv run devkit context refresh` without input before reconstructing the task.
   If `CODEX_THREAD_ID` is missing, shared or uncertain, skip lookup. Silent reuse is undetectable.
   On `CONTEXT_UNVERIFIED` or `CONTEXT_UNAVAILABLE`, use the ordinary handoff and live evidence alone.
   Without a note, skip the inspection step. Do not guess an assignment or retry with `--confirm`.
2. Check the current direction, next action, pending questions and outstanding work.
   For more than five matches page with `--offset N`. Filter by name with `uv run devkit context refresh search`,
   or by tag with `--tag research`. For duplicate names add `--task-id ID` to the name with a verified task ID.
   For truncated fields or a `progress_hint` use `--detail --offset N` at the match's zero-based position with the same filters.
   Add `--evidence` for links. Inspection selects no write target.
3. If available, use `request` to find the original conversation or handoff.
   Before acting, independently match the live request, project, worktree, ownership and latest instruction.
   Recover the original task ID, approach and origin there. Build the continuation with every attributable task and the actual state.
   For missing or conflicting evidence, hold dependent actions and request confirmation. Never restart intake.
4. Reload the approach guidance and require the same active task.
   - For SDD, check the session or handoff and any Unit records with `uv run devkit spec policy --task-context JSON`.
   - For Adaptive, check `In flight` in `.devkit/adaptive-dev.md` and any published owner per `references/current-context.md` in the `adaptive-dev` skill.
     Send the continuation on stdin to `uv run devkit config task-approach`.
5. Before retrying interrupted work, verify the original task and live ownership.
   Reconcile Git history, the index, dirty and untracked files, actual contents, workflow records and external effect receipts.
   Preserve unrelated changes and hold unsafe retries until uncertain effects are resolved.

For a changed instruction or a result to reuse, read “Check affected work with or without notes”.
For writes, read “Start a note” or “Save a decision” as needed.
For a verified direct read or suspected sharing, read “Exceptions”.
Before handoff, retirement or a move, read “Hand off and retire”.

## Check affected work with or without notes

1. When the user changes direction, at the next opportunity compare active briefs and retained conclusions.
   Include all assignments for a task-wide change. Continue independent work.
2. Send each affected delegate the current direction, reason, completion and next check through the authorized channel.
   If scope or delivery is uncertain, hold affected work and carry the hold in the handoff.
3. Before using any result, including late messages and recorded returns, check its scope, assumptions and evidence against the latest instruction.
   If a premise changes, flag dependent conclusions and actions as uncertain before reuse or handoff until rechecked.
   Preserve independently valid evidence.
4. For a task-wide correction, update each affected note separately with its own verified assignment and version.
   Follow “Save a decision” only where authorized and safe.
   No change propagates between notes. Carry uncovered work and limits in the authorized handoff.
   Treat any uncorrected note as stale.

## Start a note

1. Verify the original task in the conversation or authorized handoff.
   Adapt this example to that evidence. Use the same `request` locator for every note in the task
   and a distinct `assignment` for each. The common fields are `task_context`, `request`, `assignment` and `confirmed`.
   Git and `CODEX_THREAD_ID` supply location and caller.

```sh
uv run devkit context bind --format json <<'JSON'
{
  "task_context": {"mode":"continue","task_id":"build-7","state":"active",
                   "evidence":[{"task_id":"build-7","approach":"sdd","origin":"default"}]},
  "request":"handoff/build-7", "assignment":"review", "confirmed":true,
  "brief":"Review parser changes without pushing", "completion":"Report findings"
}
JSON
```

2. For `context bind`, add `brief` and `completion` to the common fields on stdin.
   The `name` defaults to `assignment` and must be unique within the task.
   Optional `tags` are distinct nonblank strings.
   For initial `changes`, follow “Save a decision”, for example `{"progress":"Read parser","next_action":"Check tests"}`.
   Keep the returned `generation` and `revision` (initially zero).

## Save a decision

Use a nonempty `changes` object. Give `pending` and `outstanding` one nonblank string each or `null` to clear.
Use an array of nonblank strings for `evidence` links and nonblank strings for the other fields.

1. When useful, checkpoint explicitly with the verified common fields and current version.
   For a correction replace the full `instruction` and `rationale`, including all still-active constraints and reasons.
   Recheck `next_action` and restate every open question in `pending` or it clears.
   Reaffirm existing `outstanding` work or clear it with `null`. Notify affected delegates separately.
   The command neither merges instructions nor sends them.

```sh
uv run devkit context checkpoint --format json <<'JSON'
{
  "task_context": {"mode":"continue","task_id":"build-7","state":"active",
                   "evidence":[{"task_id":"build-7","approach":"sdd","origin":"default"}]},
  "request":"handoff/build-7", "assignment":"review", "confirmed":true,
  "generation":"d5f20aa8-eda1-4e45-9018-fd0becc2da72", "revision":0,
  "changes":{"instruction":"Review the parser without pushing or changing the index",
             "rationale":"Local review only and the user will stage",
             "next_action":"Inspect the unstaged diff","outstanding":"Await parser review"}
}
JSON
```

2. For progress alone, change only the needed fields, including `progress`, `pending`, `outstanding` or `evidence` (links).
   On `completion_status=reconfirm`, verify completion at the original source.
   On `CONTEXT_STALE`, recheck the current direction and version before retrying.

## Exceptions

- Only with read access on a distinct thread and one independently verified assignment, including a version 1 Host note,
  use `uv run devkit context refresh --confirm --format json`
  with only the four common fields from “Start a note”.
- If a note's lock is missing, discovery and updates fail. A confirmed read or retirement preview can still succeed.
  An unsafe existing lock blocks both. Use the independent handoff and leave the store untouched.
- If you discover sharing, report it with `uv run devkit context bind` using the common fields, current version and `shared: true`.
  Stop reads and checkpoints for that identity in this checkout until all its notes are retired.

## Hand off and retire

1. Before retiring your own note while task evidence is active, stop and drain writes.
   Verify activity on that assignment has stopped.
2. In the authorized handoff, preserve the original task, request, project, worktree, ownership, source revision,
   unfinished changes, decisions, constraints, rationale, source links, open checks and next authorized action with verification steps.
   For an SDD Unit use existing records. For an SDD session keep the ordinary handoff without creating a Unit.
   For Adaptive follow `references/current-context.md` for pause, handoff, unfinished failure and landing.
   Keep batch sequence notes only in the Host's ignored scratchpad per `references/batch-sequence.md`.
3. Verify the destination preserves applicable conclusions, scope, source assignment and version.
   Keep the exact `generation` and `revision` you verified with that handoff.
4. Run `uv run devkit context retire --format json` with the common fields, `stopped: true`
   and that exact `generation` and `revision`. Require `retired` to be true.
   On `CONTEXT_STALE`, stop and drain again, review intervening changes and recheck the handoff before retrying.

Only for a lost version, run `uv run devkit context retire --preview` with the common fields and `stopped: true`.
Preview alone never authorizes deletion. Independently verify the matching contents and version in the handoff
before step 4. If uncertain, leave the note in place.

Before a repository move, preserve the handoff and retire stopped notes while still authorized.
Git paths are absolute. After a move, notes do not reattach automatically.
For a moved or missing checkout or unsafe store, rely on the verified handoff. Never recreate a checkout to claim a note.
