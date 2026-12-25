---
id: DESIGN-dispatch-state
title: "Private foreground dispatch state"
status: active
summary: "How the dispatch owner publishes a batch, checkpoints each attempt, detects a lost owner and admits a safe continuation."
area: delivery
related_capabilities: [CAP-DLV-agent-dispatch]
entrypoints:
  - extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/repositories/state.py
---

# [DESIGN-dispatch-state] Private foreground dispatch state

A caller can lose the foreground process between submission and reply. The state repository preserves
the last complete answer snapshot and keeps a separate record of whether another prompt is safe.

## Ownership and turn admission

`Dispatch.execute` reserves each local session with an exclusive nonblocking POSIX lock.
A run lock spans publication of every initial result, bounded execution and terminal saves.
The owner releases session locks after publishing the results. A competing writer fails with
`DISPATCH_BUSY`. Status checks the run lock without starting Node. An unlocked run with a
`running` snapshot is displayed as interrupted. The previous file stays available for inspection.
A stop request writes a marker in one attempt directory. The owner polls it while supervising its child.
Only this owner controls the process group. No PID is a recovery key.

For a fresh session the bridge requests a backend handle. On continuation the caller compares the
recorded launch binding and requests the same backend ID using an empty in-memory acpx store.
The bridge returns the handle before sending any prompt. The owner checks the ID, publishes
`outstanding: true`, then sends the go message. This order can conservatively block a session if the
owner dies between publication and submission. It prevents a second prompt racing uncertain work.
If the atomic go write fails before delivery, the owner clears the flag without submitting a turn.
After delivery, only a matching terminal response clears it. A local timeout or signal alone leaves
outstanding work unresolved.

## Record datasheet

The POSIX root is `~/.local/state/devkit/dispatch/`. The owner uses private directories (0700)
and records (0600). A run, attempt and session each receive an independent lowercase UUID4 hex
string of 32 characters. JSON snapshots are UTF-8 and replaced atomically via a same-directory
temporary file. The lock files persist independently of the kernel locks.

| Relative path | Contents and readers |
| --- | --- |
| `runs/RUN.json` | Immutable `attempts` array in assignment order. Status orders manifests by descending creation timestamp using their unchanged modification times. |
| `runs/RUN.lock` | Run ownership for status and stop. |
| `sessions/SESSION/owner.lock` | Exclusive admission for one local session. |
| `sessions/SESSION/cwd/` | Stable adapter working directory across turns. |
| `sessions/SESSION/session.json` | `binding`, ACP `backend`, most recently checkpointed `attempt_id` and Boolean `outstanding`, read by resume. |
| `attempts/ATTEMPT/owner.json` | Parent `run_id`, used by stop. |
| `attempts/ATTEMPT/result.json` | Checkpoint read by status. Fields match the result object in the [dispatch reference](../../../../reference/development/reference/dispatch.md). |
| `attempts/ATTEMPT/stop` | Empty request marker for the owning foreground process. |
| `attempts/ATTEMPT/output/` | Fresh adapter output directory for one submission. |
| `attempts/ATTEMPT/evidence/` | Verified copies with random hex names ending in `.png` or `.bin`. The result stores a SHA-256 hex digest and byte count. |

The binding stores `job` with `target`, `agent` and requested `model`, the absolute `cwd` and its
`device` and `inode`, resolved `node`, `runtime`, adapter `argv`, and the underlying `pi` and
`codex` paths where applicable. The launcher binding compares paths. Replacing a program at the
same path remains an operator trust decision.

## Reading an interrupted comparison

A two-peer manifest can contain the following array.

```json
{"attempts":["f1c41105453a4336b7fd340a988231a2","d31eeead8256413cb376431d9ae38f77"]}
```

If the first result is complete and the second records one text chunk when the owner dies,
`status RUN --format json` returns the first result unchanged followed by the second with
`state: interrupted`, `code: DISPATCH_INTERRUPTED` and `partial: true`. If the second session
has `outstanding: true`, resume refuses it even though its owner lock is free.

## Authority boundary

`CAP-DLV-agent-dispatch` owns attribution, local inspection, stop ownership, single-writer and
continuation guarantees. `ADR-dispatch-acpx-runtime` owns the transport choice.

## Update triggers

Recheck this datasheet when `Dispatch.execute`, `status`, `stop`, `resume`, the binding fields,
checkpoint schema or lock ownership change. Exercise the example with
`uv run pytest extensions/devkit-dispatch/tests/integration/features/dispatch/test_state.py extensions/devkit-dispatch/tests/e2e/features/dispatch/`.
