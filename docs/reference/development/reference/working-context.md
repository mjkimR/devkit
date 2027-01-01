# Working context commands

Use optional private notes as Host when a long task could outlast the conversation.
Keep them in a retained Host checkout. Delegates use their brief. Send changes directly and verify late results.
Use the existing SDD or Adaptive handoff for anything that must survive another checkout.

## Recover without an ID

After compaction, with read access, run `uv run devkit context refresh` in the original checkout on the same
distinct Codex thread. No input or hook is required. Verify the live request, original task evidence,
ownership and actual state independently before acting. If the thread may be shared or unavailable,
stop reads and use the independent handoff. With no note, continue from that handoff and
live evidence without guessing a confirmation. Never put secrets, personal data or transcripts into notes.

- Check all pages with `--offset N`. Each has up to five summaries. `more_decisions` is true
  exactly when `page.next` gives another offset.
- Read `instruction` after a correction and `brief` otherwise. Corrected detail includes both with the same value.
- Inspect a name with `refresh NAME`, adding `--task-id ID` for duplicates. Filter with `refresh --tag TAG`.
- Read clipped text and progress indicated by `progress_hint` with `--detail`, or include saved links with `--evidence`.
  Supply a single match or its zero-based `--offset N` with the same filters. Recheck the returned key.
- Only for an independently verified assignment, use `refresh --confirm` with the common fields below.
  It is required for version 1 and also works for version 2. Keep name and tag filters separate from confirmation.

## Temporary worktrees

For direct Host work in a temporary worktree, independently verify the retained checkout.
Use it for every note operation, including checkpoints. For example, from the temporary worktree
use `uv run devkit context bind --workspace-root /work/retained` with the input below,
`uv run devkit context refresh --workspace-root /work/retained` without input and
`uv run devkit context retire --workspace-root /work/retained` with the verified retirement input.
In the retained checkout, omit the flag. A delegated checkout needs no note cleanup.

## Inputs and results

Except for native refresh, send one UTF-8 JSON object on stdin. Include `task_context` with the
original active continuation, a stable `request` reference to independent evidence, the exact
`assignment` key and `confirmed: true`. Keep the same `request` for every note in a task.
Git and `CODEX_THREAD_ID` supply identity. Use
`--format json` to read results as an object. See [assignment errors](distribution.md#assignment-errors).

| Operation | Additional fields | Result |
| --- | --- | --- |
| `bind` | `brief`, `completion` and optional `name` (defaults to `assignment`, unique in the task), `tags` (distinct nonblank strings) and `changes` | Key, new generation and revision zero |
| `checkpoint` | `generation`, `revision` and `changes` | Same generation and next revision |
| `retire --preview` | `stopped: true` | Current generation and revision |
| `retire` | `stopped: true`, `generation` and `revision` | `retired: true` |
| `bind` to report sharing | `shared: true`, `generation` and `revision` | `shared: true` |

At bind, optional `changes` follow checkpoint validation and are saved in the same write.
Omit `changes` when there is nothing to save. An empty object is invalid.
Use these types for both operations.

| Field in `changes` | JSON value |
| --- | --- |
| `pending`, `outstanding` | One nonblank string per field, or `null` to clear that field |
| `evidence` | Array of nonblank strings for links, or an empty array for no links |
| `progress`, `next_action`, `instruction`, `rationale` | Nonblank strings |

A correction requires `instruction`, `rationale` and `next_action` together. Replace the entire direction and rationale, including
still-active constraints and reasons. Recheck the next action. Restate all open questions in
`pending` or it clears. There is no automatic merge. Reaffirm or clear
existing outstanding work. Verify completion at the original source when `completion_status=reconfirm`.
For a task-wide correction, where authorized and safe, checkpoint each affected note separately against its verified
assignment and version. One update cannot change another note. Treat uncorrected notes as stale
and carry uncovered work and limits in the handoff.
On a stale version, review intervening changes before retrying. Refresh only on a distinct thread
with read permission. If sharing is suspected, use the independent handoff.

## Example

Adapt this example to a verified active SDD task with a distinct thread. Replace the example evidence
and locator with the actual values. Keep the returned version for updates.

```sh
uv run devkit context bind --format json <<'JSON'
{
  "task_context":{"mode":"continue","task_id":"build-7","state":"active",
                  "evidence":[{"task_id":"build-7","approach":"sdd","origin":"default"}]},
  "request":"handoff/build-7","assignment":"search","confirmed":true,
  "brief":"Check the parser","completion":"Report the failing case",
  "changes":{"progress":"Read the lexer","next_action":"Run the parser tests"}
}
JSON
uv run devkit context refresh
```

## Shared callers and retirement

If the Host discovers sharing, stop reading and report sharing against its own verified note.
The hold blocks reads, checkpoints and new bindings for the thread in this checkout until the last
Host note there is retired. Silent reuse of an identifier cannot be detected. Use a verified handoff
if evidence is missing. Never claim another thread's work.

While the original task is active, stop and drain writes. Verify the handoff preserves the applicable
conclusions, scope, rationale, evidence, open checks, assignment and exact generation and revision.
Use that pair for `retire`. On `CONTEXT_STALE`, inspect the intervening changes and verify the
handoff again before retrying. Use `retire --preview` only to recover a lost version.
Check the matching contents and version independently. A preview alone never authorizes deletion.

Before moving a repository, preserve and retire notes as above. The Git common directory and
checkout root are absolute. Notes do not automatically reattach after a move.
Use the verified handoff and check the new paths and active task independently.
For inaccessible old notes follow offline recovery.

## Offline recovery

If a partial restore omits a note’s lock, discovery and updates refuse. A confirmed direct read
or retirement preview can still succeed with independent assignment evidence. An unsafe existing
lock blocks both. A successful read or preview does not show the store is safe to update.

Use the verified handoff while discovery is unavailable. Only the authorized repository owner with private
store access can isolate damage. If any prerequisite fails, leave the store untouched and hold affected work.

1. Stop note access across all linked checkouts. Confirm the exact common directory independently in a
   retained checkout. Verify private ownership, modes, regular files and absence of links as in
   `DESIGN-working-context`. For unsafe storage seek authorized filesystem repair first.
2. For a malformed record, match the diagnostic to exactly one filename by the derivation in
   `DESIGN-working-context`. A diagnostic grants no read permission. For a removed checkout, derive
   the exact slot from independent project, task and assignment evidence. Verify the old checkout,
   generation, revision, stop and handoff from authorized records. Never recreate an active task or
   rebind a reused path to gain access.
3. Preserve a private offline copy of the complete store, including holds and locks. Verify the copy.
   With explicit authority and a verified target, quarantine only that record outside the store and
   worktrees. Preserve the original bytes and permissions. Leave every lock and hold in place.
   Keep the affected keys and identities out of use. If membership or stop evidence is uncertain,
   keep access suspended until a verified consistent backup can be restored without rolling back newer saves.
4. Before releasing unaffected work, verify the remaining membership against independent assignments
   and test that held callers still receive no data. Restore a repaired record only after matching its
   key, version, contents, authority and holds and checking for intervening changes. Never remove a
   hold to unblock a read. Keep an unverified orphan quarantined and report the unresolved assignment.
