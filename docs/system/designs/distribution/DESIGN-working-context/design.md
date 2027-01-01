---
id: DESIGN-working-context
title: "Host notes across Git worktrees"
status: active
summary: "The project feature identifies one private file per assignment and serializes its updates across linked checkouts."
area: distribution
related_capabilities: [CAP-DIST-working-context]
related_domains: [DOMAIN-delivery-relationships]
entrypoints:
  - packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py
  - packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py
  - packages/devkit-dist/src/devkit_dist/features/project/services/working_context.py
---

# [DESIGN-working-context] Host notes across Git worktrees

A linked checkout can share storage with its parent while serving a different caller. The file key finds
a candidate. Only a validated binding can supply that caller's next action.

## From assignment to file

`WorkingContext.execute` checks the operation, exact request fields, observed `CODEX_THREAD_ID` and
resolved workspace root. `ResolveTaskApproach` verifies the supplied active continuation.
`ContextStore` queries Git for the top level and absolute common directory without inherited Git overrides.
Explicit operations derive the paths and caller. Requests cannot override them.
With no explicit workspace root, an independent Git lookup from the current directory checks the
resolved root before access. A redirected lookup cannot select a different checkout.
With `--workspace-root`, the specified checkout supplies the Git identity even when the Host
runs the command from a temporary worktree. A move can change the absolute common directory
in the file key or the checkout path in the binding. No lookup rewrites either path.
The store checks ancestors up to Git's excluded `.git` directory or the filesystem root.
A checkout containing the common directory outside that exclusion makes the path unsafe,
even when the caller uses a linked checkout.

The directory is `<git-common-dir>/devkit-context/` (0700). Encode the ordered array
`[project, task_id, assignment]` with Python's `json.dumps` using ASCII escapes and separators
`(",", ":")`. The lowercase SHA-256 hex digest of those ASCII bytes names `<digest>.json` and
`<digest>.lock` (0600). No user string becomes a path segment. The directory and regular files belong
to the effective user. Links, multiple file links and unexpected modes or types fail inspection.

## Discovery and shared callers

Bare refresh checks private file keys and validates the task schema and binding of every Host note. Only version 2 records with this checkout root and observed thread qualify. Host names are unique
within a task. Bind rejects conflicting request or task evidence for the same task ID.
Earlier delegate files occupy their original slots but cannot supply Host reminders.
For malformed JSON, Host schema or slot keys the diagnostic identifies the candidate by the first 16 lowercase hexadecimal digits of
SHA-256 over Python's `os.fsencode(path.name)`, including the .json suffix. Match privately against
filenames in the verified store. No absolute paths or record text enter the diagnostic.

The overview sorts by full task ID then name using Python string order. Zero-based offsets index
the filtered list before clipping. Each summary string over 120 characters becomes its first 119
characters and an ellipsis. The next offset is the starting offset plus the row count if that
sum is below the total, otherwise null. `more_decisions` reports whether that offset exists.
Full inspection uses the original row.

A reported collision creates an empty private `<digest>.hold` file (0600) in the same directory.
Derive the digest as above from `[worktree, caller]`, for example `["/work/parser","thread-b"]`.
Its presence blocks reads, checkpoints and new bindings in that checkout for the thread.
Retirement of the last Host note for the same checkout and caller releases the hold. If cleanup fails after the change, the old ID stays blocked. There is no selection file or history.

## Assignment record

One UTF-8 JSON object and a newline. Object key order is insignificant. Duplicate keys, nonfinite numbers,
unknown fields or versions and invalid types fail validation. Text is nonblank.

| Fields | Representation |
| --- | --- |
| `version`, `task` | Integer 1 or 2 and the original object with `task_id`, `approach` and `origin`. |
| `project`, `worktree`, `request`, `assignment` | Absolute common directory, absolute checkout root, stable request reference and assignment key. |
| `host`, `caller`, `role`, `scope` | New notes use the observed thread twice and `host` for role and scope. Existing Host scopes remain on disk. |
| `name`, `completion`, `brief` | Display name (defaults to assignment), initial completion condition and initial brief. |
| `tags` | Version 2 only. Ordered array of distinct nonblank strings, empty by default. |
| `generation`, `revision` | Canonical version 4 UUID string and nonnegative integer starting at zero. |
| `fields` | Object with optional `progress`, `pending`, `next_action`, `instruction`, `rationale`, ordered `evidence` string array and Host-only `outstanding`. |

Bind applies any initial `changes` to empty `fields` using the checkpoint rules before its single
write. For example, the Host binds `search` for task build-7 with `progress` and `next_action`.
The name defaults to `search`. The revision starts at zero. A checkpoint against that generation and revision saves a decision and advances
the revision to one. A delayed write with revision zero fails. Retirement removes the note.
Reusing its key creates a new generation, so a delayed write cannot match even at revision zero.

## Concurrency and corrections

Only a fresh bind initializes storage. Refresh and checkpoint lock the existing directory
in shared mode. Checkpoint also locks the slot exclusively. Bind, a sharing report and
retirement take the directory lock exclusively before locking the slot. Preview reads an
atomic record. Every mutation verifies its target under lock. Retirement leaves the slot lock file.

If a partial restore omits a note's lock, discovery rejects the record and a mutation cannot
recreate that lock for the existing note. Confirmed refresh and retirement preview read the
specific record without taking its slot lock. They can still succeed when only the lock is absent.
Both check an existing lock for safety. Neither repairs storage or relaxes assignment checks.

A new instruction supplies a rationale and next check. It clears the previous question unless
restated. Outstanding work requires explicit review. No text merges with an earlier instruction.
A corrected summary omits `brief`. Detail exposes the current instruction under both `brief` and
`instruction`. Both views report `completion_status=reconfirm` in place of the initial completion.
Only the summary adds `progress_hint` when `progress` exists, using the filtered row index. Version 1 lacks tags and
remains confirmed-only. A checkpoint preserves its format. Delegate files with role `reader` or `writer` are excluded from Host validation after file and key checks.

## Authority boundary

`CAP-DIST-working-context` owns the read, update and refusal rules. `CAP-DIST-sync-and-transactions`
owns task resolution. `INV-request-ownership` governs published ownership. Independent confirmation
and stop evidence come from the handoff. These files offer no protection against hostile same-user access.

## Update triggers

Recheck the example when `devkit context`, task evidence, file keys, version fields, permissions, locking
or `CONTEXT_STALE` changes. Run
`uv run pytest packages/devkit-dist/tests/e2e/cli/test_working_context.py packages/devkit-dist/tests/integration/features/project/test_context_store.py`.
