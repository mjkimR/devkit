---
id: CAP-DIST-working-context
title: Recover a private assignment note
summary: "A bound Codex thread can recover a compact direction and evidence locator before it knows the task. Local notes confer no authority and are optional for every task."
area: distribution
status: active
usecases: [UC-route-development-intent]
entrypoints:
  - packages/devkit-dist/src/devkit_dist/features/project/cli.py
  - packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py
  - packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py
---

# [CAP-DIST-working-context] Recover a private assignment note

## 1. Summary

An agent can forget a receipt and still recover the next check that replaced an obsolete instruction.
The Host and each delegate have separate notes. The Host sends changes through a handoff
and can also correct an active delegate’s saved brief without reading its progress.

## 2. Scope & Boundary

- **In-Scope**. Explicit binding, discovery, confirmed reads, explicit corrections, conditional changes and retirement in one Git repository.
  The command checks the observed caller against truthful handoff evidence within one user's permissions.
  It cannot authenticate the Host or isolate files from arbitrary same-user processes.
- **Out-of-Scope**. `CAP-DIST-sync-and-transactions` resolves the original task.
  `INV-request-ownership` governs published ownership. `CAP-DIST-context-and-playbooks` loads guidance.
  `CAP-HARN-agent-guidance` covers interruption and handoff. Adaptive batch sequence notes stay under
  `CAP-DLV-adaptive-development#host-scratchpad`.

## 3. Business Rules & Policies

1. **Optional notes**: Agents MUST retain the ordinary verification, handoff and completion paths without notes.
   `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
2. **Binding**: WHEN the authorized Host binds an empty assignment with active task evidence, the command MUST
   issue a fresh generation at revision zero for that project, worktree, task, request, assignment, role, scope and caller.
   `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
3. **No authority**: Agents MUST NOT use a note or receipt as proof of task selection, ownership, approval, permission or completion.
4. **Private refresh**: WHEN a caller confirms its current assignment, refresh MUST return only that caller's
   current summary and version, with full text, private progress and evidence links available on request.
   `packages/devkit-dist/tests/integration/cli/test_context.py`
5. **Independent proof**: WHEN a distinct Codex thread runs bare refresh in its bound checkout,
   refresh MUST return only the caller's active native reminders, including current corrections,
   pending decisions, outstanding work and next checks, without requiring task or assignment input.
   `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
6. **Ambiguous lookup**: IF identity is missing or conflicting, THEN lookup MUST withhold private values and
   direct the caller to recover the verified brief or original task evidence.
   `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
7. **Read only**: Loading guidance, refresh and preview MUST leave notes, bindings, task selection and workflow state unchanged.
   `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
8. **Scoped update**: WHEN checkpointing, the command MUST accept only the confirmed Host's or writer's permitted
   fields against the observed generation and revision and reject any mismatched location, caller, role or scope.
   `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
9. **Correction**: WHEN recording an instruction or rationale, a caller MUST supply both and replace the obsolete
   direction with the required check in the same checkpoint.
   `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
10. **Concurrent saves**: The store MUST apply each update atomically without losing a successful update to another assignment.
    `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
11. **Retirement**: WHEN the Host retires or replaces a binding, the store MUST invalidate its generation even after name reuse.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
12. **No resurrection**: A checkpoint MUST NOT create a note or change its binding.
    `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
13. **Local data**: The store MUST keep notes outside tracked files, sync, boundary records and project handoffs.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
14. **Data minimization**: Agents MUST exclude secrets, personal data and transcripts from inputs and logs.
15. **Unsafe storage**: IF the store is unsafe, inaccessible or malformed, THEN the command MUST refuse without
    exposing or overwriting stored content.
    `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
16. **Recovery preview**: WHEN the authorized Host verifies task, ownership, assignment and the former caller's stop
    or cessation of the Host's own activity on that assignment,
    preview MUST return just the matching generation and revision without requiring a receipt.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
17. **Conditional mutation**: IF the observed version has changed, THEN checkpoint, replacement and retirement
    MUST refuse with `CONTEXT_STALE` (exit 2) without changing the current record.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
18. **Unavailable identity**: IF the checkout, distinct thread or native binding is missing, THEN
    native refresh MUST return `CONTEXT_UNVERIFIED` (exit 2) without private data.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
19. **Concurrent names**: WHEN adding Host work, bind MUST require a separate assignment key and
    a unique active Host name within the task.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
20. **Conflicting callers**: IF a binding would mix roles or give a child multiple assignments in
    one checkout, THEN bind MUST refuse without changing the bindings.
    `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
21. **Scoped inspection**: WHEN inspecting by name or tag, refresh MUST filter only readable
    assignments without selecting a write target.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
22. **Exact target**: A save, replacement or retirement MUST require the explicit verified task
    and assignment even when only one note remains.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
23. **Preserve conclusions**: Before retirement the Host MUST verify that applicable conclusions,
    source assignment and version, scope, rationale, open checks and evidence survive in a permitted
    parent note or handoff.
24. **Reported sharing**: WHEN the binding Host reports a shared caller with current evidence,
    refresh MUST withhold native and confirmed views for that identity in the checkout until its
    last binding there is withdrawn.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
25. **Self retirement**: WHEN the Host attests to its own assignment stop, preview and apply MUST
    check the stored Host role, owner, caller and assignment. Delegates cannot attest to their own stop.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
26. **Correction target**: IF the observed authorized Host and exact supplied assignment do not match
    the bound Host and a live reader or writer binding, THEN `correct` MUST refuse without exposing
    private content or changing the note.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
27. **Correction version**: WHEN a verified Host previews a correction, the command MUST return only
    the matched generation and revision.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
28. **Conditional correction**: IF the target disappeared on apply or its version differs, THEN the
    command MUST return `CONTEXT_STALE` (exit 2) without changing the note.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
29. **Corrected brief**: WHEN the Host applies a valid correction to the observed version, the command
    MUST replace the assignment's direction, reason, completion and next check together in one revision
    of that generation while preserving private progress and unrelated assignments.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
30. **Protected direction**: WHEN refreshing a corrected assignment, the command MUST present the latest
    Host correction as controlling over any saved local action even after subsequent checkpoints or
    replacement within the same role and scope.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
31. **Changed replacement brief**: IF a same-role, same-scope replacement of a corrected binding
    supplies a different brief or completion without a matching complete replacement correction,
    THEN the command MUST refuse with `ARGUMENT_INVALID` (exit 2) and leave the binding intact.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
32. **Limited transfer**: WHEN replacement changes role or scope, the command MUST exclude the former
    correction along with private progress from the new binding.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
33. **Current replacement**: WHEN changing writer identity, the bound or effective brief, or completion, the command MUST
    discard the former local instructions, next action and open questions while preserving eligible progress.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
34. **Masked action**: IF a writer supplies a new action under a live Host correction, THEN checkpoint MUST
    refuse the entire save with `ARGUMENT_INVALID` (exit 2) and direct the writer to the Host.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
35. **Resolved questions**: WHEN a caller clears a permitted pending or outstanding field, checkpoint MUST
    remove only the selected field unless the request also changes other fields.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
36. **Bounded reminders**: Default refresh MUST limit a page to five summaries, mark clipped values,
    signal additional results and offer complete inspection before acting.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
37. **Outstanding work**: IF a Host changes the instruction without reaffirming or clearing existing
    outstanding work, THEN checkpoint MUST refuse with `ARGUMENT_INVALID` (exit 2).
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`

## 4. Interfaces & Data Contracts

`devkit context` offers `bind [--replace [--preview]]`, `refresh [NAME [--task-id ID] | --tag TAG | --confirm] [--offset N] [--detail] [--evidence]`,
`checkpoint`, `correct [--preview]` and `retire [--preview]`. A new binding permits native reminders. Earlier bindings stay
confirmed-only until verified replacement. A session ID alone cannot distinguish agents.
Use a verified brief when a distinct thread or read grant is unavailable.
Confirmed operations take one UTF-8 JSON object on stdin. Native refresh ignores stdin.
A correction targets one child with verified Host and child identity. Preview and apply return only
the version. All views of a Host-corrected delegate note show the Host direction, rationale, completion and required
check. Local progress remains unverified. No successful command proves delivery.
One match gives a summary. Several matches or a tag filter give a task-ordered overview.
A name must resolve to exactly one match. Detail and evidence inspect one match or one indexed row.
Reconfirm completion at the source after a local correction and restate any pending question that still applies.
The request points back to independent evidence. A clipped value requires inspection before use.
A checkpoint may omit Git location, native caller and bound role and scope. It still needs the confirmed
active continuation, request, exact assignment and version.
On success (exit 0), `--format text` prints one `CONTEXT` sentinel per result plus any requested `EVIDENCE` lines.
`--format json` emits one object. Failures use the shared advisory boundary, including
`CONTEXT_UNVERIFIED`, `CONTEXT_STALE` and `CONTEXT_UNAVAILABLE` (exit 2).
See the [distribution reference](../../../reference/development/reference/distribution.md#assignment-notes)
for payloads and remedies and `DESIGN-working-context` for storage.
