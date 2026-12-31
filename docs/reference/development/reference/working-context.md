# Working context commands

Use `uv run devkit context bind` once the Host has verified an assignment and a distinct thread. After context loss, verify the read grant and distinct thread first.
Run `uv run devkit context refresh` in the same checkout with no arguments or input. See
[discovery and filtering](distribution.md#assignment-notes) for the result and the checks required before acting.

`CAP-DIST-working-context` defines the command contract. `DESIGN-working-context` describes
storage and concurrency. The [example](#example) uses a disposable project.

## Confirm a read with independent evidence

| Source | What to recover for `refresh --confirm` |
| --- | --- |
| Git and shell | Obtain `project` with `git rev-parse --path-format=absolute --git-common-dir`, `worktree` with `git rev-parse --show-toplevel` and `caller` from `CODEX_THREAD_ID`. Supply all three. The command checks them against the environment. |
| Independent handoff or verified active record | Reconstruct `task_context` with the original ID, approach and origin and all attributable evidence. Verify the request reference, assignment key, role and exact scope. Only then set `confirmed: true`. |
| Successful read | Recover the current summary and version. Use `--detail` for full text and private progress. No cached generation or revision is needed. |

Before resuming, compare the result with current instructions, ownership, files and any unresolved effects.
Read success grants no permission to write or retry. A reader cannot checkpoint. An authorized writer
or Host can use the returned version to checkpoint within its existing scope.

## Inputs and results

Each operation other than native refresh takes one UTF-8 JSON object on stdin with unique keys and no extra fields.
Text fields require nonblank strings. Exclude secrets, personal data and transcripts.

- Except for the shorter checkpoint input below, include `task_context` (the [active continuation](distribution.md#task-approach) object), `project` (canonical absolute
  common Git directory), `worktree` (canonical absolute checkout root), `request` (stable request reference)
  and `assignment` (stable key). Use `request` to locate a permitted original, for example the existing
  SDD Unit and its handoff, the SDD session handoff or the matching In flight entry in
  `.devkit/adaptive-dev.md`. A path alone cannot supply missing task evidence. Keep the original task
  and continuation independently in the handoff. If they cannot be recovered, hold dependent work.
- For Host operations add `host` (observed Host thread) and `authorized: true`.
  Bind early after verifying the shell ID. For a delegate, compare its distinct ID from spawn
  (when it identifies the shell) or early handoff with the Host and siblings. Use role `host`
  and key `host` for the main assignment. Additional Host assignments need separate keys
  and unique Host names within the task. A child has one `reader` or `writer` assignment per checkout.
- For confirmed reads add `caller` (observed thread), `role`, exact `scope`
  and `confirmed: true`. A thread match or old receipt alone proves no assignment.

| Operation | Additional input | Result |
| --- | --- | --- |
| `bind` | Host fields plus `caller`, `role`, `scope`, `name`, `completion`, `brief` and optional `tags` (array of distinct nonblank strings). | Nonsecret receipt with `assignment`, UUID `generation` and integer `revision` starting at 0. |
| `bind` to report a collision | Five common fields and Host fields plus `caller`, `generation`, `revision` and `shared: true`. | `{"shared": true}` without a new assignment. |
| `refresh --confirm [--detail] [--evidence]` | Confirmed read fields. No name or receipt needed. | A summary by default. Only `--evidence` includes saved links. |
| `checkpoint` | `task_context`, `request`, `assignment`, `confirmed: true`, observed `generation`, `revision` and nonempty `changes`. | Generation and incremented revision. |
| `correct --preview` | Host fields and the child's exact `caller`, `role` and `scope` from the live binding. | Generation and revision only. |
| `correct` | Correction preview input plus observed pair and `correction` below. | Same generation and incremented revision only. |
| `bind --replace --preview` or `retire --preview` | Host fields plus independently verified `previous_caller` and `stopped: true`. | Generation and revision only. |
| `bind --replace` | Preview input plus observed pair and replacement bind fields. | Fresh receipt. Only unchanged role and scope retain progress. |
| `retire` | Preview input plus observed pair after preserving handoff facts. | `{"retired": true}`. |

For checkpoint only, omit `project`, `worktree`, `caller`, `role` and `scope` after verifying them.
Git and the shell supply the location and caller. The current generation fixes permissions. Any supplied
values have to match. Never use the reminder itself to reconstruct the active continuation.

Host and writer checkpoints accept `progress`, `pending`, `next_action` and `evidence` (array of links).
Include `instruction`, `rationale` and `next_action` together for a correction. Only the Host may add
`outstanding`. Use `{"pending":null}` or `{"outstanding":null}` to resolve a field.
A new instruction supersedes the old brief, completion and pending question. Reconfirm completion
at the source when `completion_status=reconfirm`. Restate any still-open question in the same save.
Explicitly carry or clear existing Host `outstanding` in that save or expect `ARGUMENT_INVALID`. Readers cannot checkpoint. Recheck ownership and the previous caller's stop before replacement or retirement.

## Correct one live assignment

Notify the affected delegate separately. In its checkout the binding Host can use
`uv run devkit context correct --preview --format json` without stopping the child or having a Host note.
Use the five common fields and Host fields above plus the child identity from the verified bind handoff.
For `uv run devkit context correct --format json`, add the returned `generation` and `revision` and a
`correction` object with these four fields. Include every still-applicable constraint.

```json
{"instruction":"Review empty input only","rationale":"The user paused edits","completion":"Report one finding","next_action":"Inspect the empty input test"}
```

After a competing save, review the live assignment and repeat preview before deciding whether to retry.
Bare, confirmed and filtered reads show `direction_source=host` and the current brief, instruction,
rationale, completion and next action. Detail adds `progress_status=unverified`. A fresh checkpoint
can supply progress. Trying to set a masked action returns `ARGUMENT_INVALID` without saving anything.
Send proposed changes to the Host and submit progress separately. Verify the latest brief before acting.
Delivery and cancellation need their own checks. Hold uncertain work and recheck late results.

For `bind --replace` with unchanged role and scope, reuse the corrected brief and completion.
To supersede a correction, verify the change and include a complete `correction` matching both bind
fields. Omit it on an uncorrected assignment or a change of role or scope. Changed access drops private
progress and correction. When a writer changes or a brief or completion changes with unchanged access, replacement retains
private progress and links while discarding obsolete actions and questions. Preserve applicable questions in the handoff. Send only permitted current instructions in the new brief.

## Shared callers and retirement

If two actors report the same ID in a checkout, withhold child access before any lookup.
For an existing binding, have its authorized Host report the collision using the current pair.
If the version is lost, verify cessation and preview first. The hold blocks native and confirmed
reads for the ID in that checkout until withdrawal of the last affected binding there.
If reporting fails, stop using that route. Use briefs until verified replacement onto distinct threads.
The command cannot detect silent reuse of an identical environment.

To close search, verify that its activity has stopped. Check each delegate's independent stop and report.
Transfer applicable findings with source assignment and version, scope, rationale, open checks and
evidence to an authorized parent checkpoint or handoff. Reread the destination. Retire stopped children
one at a time, then search by exact assignment and version. The Host can continue navigation.
For a Host's own note, `stopped: true` refers to that assignment. A delegate cannot attest to its own stop.
After interruption compare retained sources with remaining bindings. After a stale preview recheck the
new facts before repeating it.

Before an SDD Planning or Development worktree disappears, complete this transfer and retirement
while the task is active, including before a command that merges and cleans up automatically.
Otherwise a new checkout at the same path could expose an orphan to the old caller.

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

## Example

Run this simulation from the project root. It uses a disposable Git repository and synthetic caller
to demonstrate both reads after one binding.

```sh
uv run python - <<'PYTHON'
import json, os, pathlib, subprocess, sys, tempfile

with tempfile.TemporaryDirectory() as directory:
    root = pathlib.Path(directory).resolve()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    task = {"task_id": "demo", "approach": "sdd", "origin": "default"}
    common = dict(task_context=dict(mode="continue", state="active", task_id="demo", evidence=[task]),
                  project=str(root / ".git"), worktree=str(root), request="demo-request",
                  assignment="host", caller="example", role="host", scope="README.md")

    def run(*args, **fields):
        proof = common
        if args[0] == "checkpoint":
            proof = {key: common[key] for key in ("task_context", "request", "assignment")}
        return json.loads(subprocess.check_output(
            [sys.executable, "-m", "devkit_dist", "context", *args, "--format", "json"],
            cwd=root, env=dict(os.environ, CODEX_THREAD_ID="example"),
            input=json.dumps({**proof, **fields}).encode()))

    receipt = run("bind", host="example", authorized=True, name="Review",
                  completion="Report findings", brief="Inspect the README")
    run("checkpoint", **receipt, confirmed=True,
        changes=dict(instruction="Leave the index alone", rationale="Separate staging",
                     next_action="Inspect the unstaged diff"))
    first = subprocess.check_output(
        [sys.executable, "-m", "devkit_dist", "context", "refresh"],
        cwd=root, env=dict(os.environ, CODEX_THREAD_ID="example"), stdin=subprocess.DEVNULL)
    assert b"Inspect the unstaged diff" in first and b"Verify" in first
    print(run("refresh", "--confirm", confirmed=True)["next_action"])
PYTHON
```

Expect `Inspect the unstaged diff`. See [assignment errors](distribution.md#assignment-errors) on refusal.
