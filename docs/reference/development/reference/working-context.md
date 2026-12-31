# Working context commands

Use optional private notes as Host when a long task could outlast the conversation.
Keep them in the Host checkout. Delegates use their brief. Send changes directly and verify late results.
Use the existing SDD or Adaptive handoff for anything that must survive another checkout.

## Recover without an ID

After compaction, run `uv run devkit context refresh` in the original checkout on the same
distinct Codex thread. No input or hook is required. Verify the live request, original task evidence,
ownership and actual state independently before acting. If the thread may be shared or unavailable,
use the handoff instead. Never put secrets, personal data or transcripts into notes.

- Check all pages with `--offset N`. Each has up to five summaries.
- Inspect a name with `refresh NAME`, adding `--task-id ID` for duplicates. Filter with `refresh --tag TAG`.
- Read clipped text and progress with `--detail`, or include saved links with `--evidence`.
  Supply a single match or its zero-based `--offset N` with the same filters. Recheck the returned key.
- For an older version 1 note use `refresh --confirm` with the common fields below. This also works for version 2.

## Inputs and results

Except for native refresh, send one UTF-8 JSON object on stdin. Include `task_context` with the
original active continuation, a stable `request` reference to independent evidence, the exact
`assignment` key and `confirmed: true`. Git and `CODEX_THREAD_ID` supply identity. Use
`--format json` to read results as an object. See [assignment errors](distribution.md#assignment-errors).

| Operation | Additional fields | Result |
| --- | --- | --- |
| `bind` | `name` unique in the task, `brief`, `completion` and optional `tags` (unique strings) | Key, new generation and revision zero |
| `checkpoint` | `generation`, `revision` and `changes` | Same generation and next revision |
| `retire --preview` | `stopped: true` | Current generation and revision |
| `retire` | `stopped: true`, `generation` and `revision` | `retired: true` |
| `bind` to report sharing | `shared: true`, `generation` and `revision` | `shared: true` |

A checkpoint can update `progress`, `pending`, `outstanding`, `next_action` or `evidence` (an array
of links). Set `pending` or `outstanding` to `null` to clear it. A correction requires `instruction`,
`rationale` and `next_action` together. It clears any pending question unless restated. Reaffirm or clear
existing outstanding work. Verify completion at the original source when `completion_status=reconfirm`.
On a stale version reread the note and review the intervening change before deciding what to save.

## Example

Adapt this example to a verified active SDD task with a distinct thread. Replace the example evidence
and locator with the actual values. Keep the returned version for updates.

```sh
uv run devkit context bind --format json <<'JSON'
{
  "task_context":{"mode":"continue","task_id":"build-7","state":"active",
                  "evidence":[{"task_id":"build-7","approach":"sdd","origin":"default"}]},
  "request":"handoff/build-7","assignment":"search","confirmed":true,
  "name":"Search","brief":"Check the parser","completion":"Report the failing case",
  "tags":["research"]
}
JSON
uv run devkit context refresh --tag research
```

## Shared callers and retirement

If the Host discovers sharing, stop reading and report sharing against its own verified note.
The hold blocks reads, checkpoints and new bindings for the thread in this checkout until the last
Host note there is retired. Silent reuse of an identifier cannot be detected. Use a verified handoff
if evidence is missing. Never claim another thread's work.

While the original task is active, preserve applicable findings and open checks in the authorized
handoff and verify them there. Stop work on the note, then retire it in the original checkout.
A delegated checkout can be removed without a note operation.

## Offline recovery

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
