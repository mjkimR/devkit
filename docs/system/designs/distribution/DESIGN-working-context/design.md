---
id: DESIGN-working-context
title: "Assignment notes across Git worktrees"
status: active
summary: "The project feature identifies one private file per assignment and serializes its updates across linked checkouts."
area: distribution
related_capabilities: [CAP-DIST-working-context]
related_domains: [DOMAIN-delivery-relationships]
entrypoints:
  - packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py
  - packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py
---

# [DESIGN-working-context] Assignment notes across Git worktrees

A linked checkout can share storage with its parent while serving a different caller. The file key finds
a candidate. Only a validated binding can supply that caller's next action.

## From assignment to file

`WorkingContext.execute` checks the operation, exact request fields, observed `CODEX_THREAD_ID` and
resolved workspace root. `ResolveTaskApproach` verifies the supplied active continuation.
`ContextStore` queries Git for the top level and absolute common directory without inherited Git overrides.
When supplied, both paths must match the canonical checkout and project.
With no explicit workspace root, an independent Git lookup from the current directory checks the
resolved root before access. A redirected lookup cannot select a different checkout.
The store checks ancestors up to Git's excluded `.git` directory or the filesystem root.
A checkout containing the common directory outside that exclusion makes the path unsafe,
even when the caller uses a linked checkout.

The directory is `<git-common-dir>/devkit-context/` (0700). Encode the ordered array
`[project, task_id, assignment]` with Python's `json.dumps` using ASCII escapes and separators
`(",", ":")`. The lowercase SHA-256 hex digest of those ASCII bytes names `<digest>.json` and
`<digest>.lock` (0600). No user string becomes a path segment. The directory and regular files belong
to the effective user. Links, multiple file links and unexpected modes or types fail inspection.

## Discovery and shared callers

Bare refresh checks every private record against its filename, project, task schema and binding before
rendering. Only version 2 records with this checkout root and observed thread qualify. A child holds one
assignment per checkout. Host names are unique within a task. Bind rejects conflicting request or task
evidence for the same task ID. The overview sorts by task ID then name using Python string order.
It shows the brief when no next action exists and omits progress and evidence links.
For corrected assignments it always includes the effective brief and completion.

A confirmed collision creates an empty private `<digest>.hold` file (0600) in the same directory.
Derive the digest as above from `[worktree, caller]`, for example `["/work/parser","thread-b"]`.
Its presence blocks both reads for the caller there before filtering. Replacing or retiring the last
binding for that checkout and caller removes the hold. If cleanup fails after the change, the old ID stays blocked. There is no selection file or history.

## Assignment record

One UTF-8 JSON object and a newline. Object key order is insignificant. Duplicate keys, nonfinite numbers,
unknown fields or versions and invalid types fail validation. Text is nonblank.

| Fields | Representation |
| --- | --- |
| `version`, `task` | Integer 1 or 2 and the original object with `task_id`, `approach` and `origin`. |
| `project`, `worktree`, `request`, `assignment` | Absolute common directory, absolute checkout root, stable request reference and assignment key. |
| `host`, `caller`, `role`, `scope` | Binding Host and assigned thread IDs, role and exact scope. Host roles have equal thread IDs and reserve the main key `host`. |
| `name`, `completion`, `brief` | Display name, completion condition and current authorized brief. |
| `tags` | Version 2 only. Ordered array of distinct nonblank strings, empty by default. |
| `generation`, `revision` | Canonical version 4 UUID string and nonnegative integer starting at zero. |
| `fields` | Object with optional `progress`, `pending`, `next_action`, `instruction`, `rationale`, ordered `evidence` string array and Host-only `outstanding`. Readers have an empty object. |
| `correction` | Optional for a reader or writer in either version. Exactly four nonblank strings. `instruction` matches `brief`, `completion` matches the binding, and `rationale` and `next_action` give the reason and required check. |

For example, the linked parser checkout after one checkpoint has this record (formatted for reading).

```json
{
  "version": 2, "tags":["research"], "task": {"task_id":"build-7","approach":"sdd","origin":"default"},
  "project":"/work/app/.git", "worktree":"/work/parser", "request":"build-7-request",
  "assignment":"parser", "host":"thread-a", "caller":"thread-b", "role":"writer",
  "scope":"src/parser/", "name":"Parser", "completion":"Parser tests pass",
  "brief":"Check empty input", "generation":"0699d33a-8d6c-44bc-b8f2-42b2939e80ca",
  "revision":1, "fields":{"progress":"Reproduced","next_action":"Run parser tests"}
}
```

## Compare and replace

The same example at version 1 omits `tags` and allows only confirmed reads.
A checkpoint preserves the format. Verified replacement emits version 2.

Only a fresh bind initializes storage. Refresh takes a shared lock on the existing directory.
Bind, collision report, replacement and retirement take an exclusive directory lock first, then
the target slot lock. Checkpoint and correction take only the slot lock. Each lock waits up to ten seconds.
Preview reads one complete record without locking. Before mutation the command
rereads the file, validates schema, task, location and caller evidence and compares any required version.
Checkpoint merges local fields and increments the revision. A Host correction updates the brief,
completion and separate correction object together, advancing the revision once. Both use atomic
file replacement. A later checkpoint can change local fields but each refresh overlays the Host
instruction, rationale and next action on those fields. Detail labels progress unverified.
Replacement gives a fresh generation at revision zero. Only unchanged role and scope retain fields
and correction. A changed brief or completion then needs a full matching replacement correction
if there was a correction.

If a checkpoint advances the example to revision 2 after a Host preview of revision 1, correction returns
`CONTEXT_STALE`. With a fresh review of revision 2 the Host can apply this change at revision 3.

```json
{"instruction":"Review empty input only","rationale":"The user paused edits","completion":"Report one finding","next_action":"Inspect the empty input test"}
```

If the correction wins at revision 1 instead, the writer’s save against revision 1 is stale.
Retirement unlinks only the matching note. Keeping the lock file lets a future bind
serialize with outstanding writers. A read racing retirement can find no record.

## Authority boundary

`CAP-DIST-working-context` owns the read, update and refusal rules. `CAP-DIST-sync-and-transactions`
owns task resolution. `INV-request-ownership` governs published ownership. Independent confirmation
and stop evidence come from the handoff. These files offer no protection against hostile same-user access.

## Update triggers

Recheck the example when `devkit context`, task evidence, file keys, version fields, permissions, locking
or `CONTEXT_STALE` changes. Run
`uv run pytest packages/devkit-dist/tests/e2e/cli/test_working_context.py packages/devkit-dist/tests/integration/features/project/test_context_store.py`.
