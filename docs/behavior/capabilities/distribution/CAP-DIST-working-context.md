---
id: CAP-DIST-working-context
title: Recover personal Host notes
summary: "A Host can bind work once, recover decisions on its distinct Codex thread without a task ID and retire the version preserved at handoff. Local notes remain optional and confer no authority."
area: distribution
status: active
usecases: [UC-route-development-intent]
entrypoints:
  - packages/devkit-dist/src/devkit_dist/features/project/cli.py
  - packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py
  - packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py
---

# [CAP-DIST-working-context] Recover personal Host notes

## 1. Summary

The Host can recover current decisions and open work across compaction. Delegates use their
briefs and return results through ordinary channels. `ADR-host-working-notes` explains the split.

## 2. Scope & Boundary

- **In-Scope**. Explicit binding, discovery, confirmed reads, conditional changes and retirement in one Git repository.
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
   issue a fresh generation at revision zero for its own Git project, checkout, task, request,
   assignment key and observed thread. It MUST reject supplied identities and locations.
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
8. **Scoped update**: WHEN checkpointing, the command MUST accept only the confirmed Host's permitted
   fields against the observed generation and revision and reject any mismatched task, request, location or caller.
   `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
9. **Correction**: WHEN recording an instruction or rationale, a caller MUST supply both and replace the obsolete
   direction with the full current instruction, rationale and next action in the same update.
   `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
10. **Concurrent saves**: The store MUST apply each update atomically without losing a successful update to another assignment.
    `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
11. **Retirement**: WHEN the Host retires a binding, the store MUST invalidate its generation even after name reuse.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
12. **No resurrection**: A checkpoint MUST NOT create a note or change its binding.
    `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
13. **Local data**: The store MUST keep notes outside tracked files, sync, boundary records and project handoffs.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
14. **Data minimization**: Agents MUST exclude secrets, personal data and transcripts from inputs and logs.
15. **Unsafe storage**: IF the store is unsafe, inaccessible or malformed, THEN the command MUST refuse without
    exposing or overwriting stored content.
    `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
16. **Recovery preview**: WHEN the Host confirms the task and cessation of its own work on the note,
    preview MUST return just the matching generation and revision without requiring a receipt.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
17. **Conditional mutation**: IF the observed version has changed, THEN checkpoint and retirement
    MUST refuse with `CONTEXT_STALE` (exit 2) without changing the current record.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
18. **Unavailable identity**: IF the checkout, distinct thread or native binding is missing, THEN
    native refresh MUST return `CONTEXT_UNVERIFIED` (exit 2) without private data.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
19. **Concurrent names**: WHEN adding Host work, bind MUST require a separate assignment key and
    a unique active Host name within the task, defaulting an omitted name to the assignment key.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
20. **Prior delegate records**: The command MUST leave older delegate records private and unchanged.
    Their keys remain occupied. Other Host investigations can continue.
    `packages/devkit-dist/tests/integration/features/project/test_context_store.py`
21. **Scoped inspection**: WHEN inspecting by name or tag, refresh MUST filter only readable
    assignments without selecting a write target.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
22. **Exact target**: A save or retirement MUST require the explicit verified task
    and assignment even when only one note remains.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
23. **Preserve conclusions**: Before retirement the Host MUST verify that applicable conclusions,
    source assignment and version, scope, rationale, open checks and evidence survive in a permitted
    parent note or handoff.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
24. **Reported sharing**: WHEN the binding Host reports a shared caller with current evidence,
    the CLI MUST withhold note contents, new bindings and checkpoints for that identity in the checkout until its
    last Host binding there is withdrawn.
    `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
25. **Self retirement**: WHEN the Host attests to its own assignment stop, preview and apply MUST
    check the stored Host role, owner, caller and assignment.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
26. **Resolved questions**: WHEN a caller clears a permitted pending or outstanding field, checkpoint MUST
    remove only the selected field unless the request also changes other fields.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
27. **Bounded reminders**: Default refresh MUST limit a page to five summaries, mark clipped values,
    signal additional results exactly when a next page exists and offer complete inspection before acting.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
28. **Outstanding work**: IF a Host changes the instruction without reaffirming or clearing existing
    outstanding work, THEN checkpoint MUST refuse with `ARGUMENT_INVALID` (exit 2).
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
29. **Initial changes**: WHEN a new Host binding includes `changes`, bind MUST apply checkpoint validation
    and save the initial fields atomically with the binding at revision zero.
    `packages/devkit-dist/tests/unit/features/project/test_working_context.py`
30. **Current direction**: Default summaries MUST show direction once, using `instruction` after a correction
    and `brief` otherwise.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
31. **Progress hint**: WHEN a summary hides saved progress, refresh MUST provide a `progress_hint`
    for inspecting that row without exposing the progress text.
    `packages/devkit-dist/tests/integration/cli/test_context.py`
32. **Verified retirement**: WHEN retiring a note, the Host MUST stop and drain writes and use the exact
    generation and revision independently verified in the handoff or parent note.
    `packages/devkit-development/tests/integration/bundles/test_context_retirement.py`

## 4. Interfaces & Data Contracts

`devkit context` offers `bind`, `refresh [NAME [--task-id ID] | --tag TAG | --confirm] [--offset N] [--detail] [--evidence]`,
`checkpoint` and `retire [--preview]`. The Host uses a distinct Codex thread. If unavailable,
use the ordinary handoff. Confirmed operations take one UTF-8 JSON object on stdin.
Native refresh ignores stdin. Version 1 notes require `--confirm`.
One match gives a summary. Several matches or a tag filter give a task-ordered overview.
A name must resolve to exactly one match. When discovery reaches name filtering with no task ID and finds zero or multiple matches,
the same refusal suggests adding a verified task ID if the name repeats across tasks.
When notes are absent, use the independent handoff. Read only with permission on a distinct
thread. Stop reads on a shared or uncertain thread.
Detail and evidence inspect one match or one indexed row.
Reconfirm completion at the source after a local correction and restate any pending question that still applies.
The request points back to independent evidence. A clipped value requires inspection before use.
All explicit requests carry `task_context`, `request`, `assignment` and `confirmed: true`.
Each operation accepts `--workspace-root` to select a verified retained checkout.
Git supplies the project and checkout. `CODEX_THREAD_ID` supplies the caller.
Updates and retirement require an observed generation and revision.
For otherwise valid `bind` and `checkpoint` requests, invalid types in known `changes` fields produce `ARGUMENT_INVALID`
(exit 2) with the field and expected type. Diagnostics omit supplied values and unknown keys.
Discovery and mutation of an existing note require its private lock file. If only that file is
absent, confirmed refresh and retirement preview can still succeed. An unsafe lock blocks both.
Preview only recovers a lost version. It cannot establish that the handoff covers it.
If retirement is stale, review the intervening change and verify preservation again.
On success (exit 0), `--format text` prints one `CONTEXT` sentinel per result plus any requested `EVIDENCE` lines.
`--format json` emits one object. Failures use the shared advisory boundary, including
`CONTEXT_UNVERIFIED`, `CONTEXT_STALE` and `CONTEXT_UNAVAILABLE` (exit 2).
See the [distribution reference](../../../reference/development/reference/distribution.md#assignment-notes)
for payloads and remedies and `DESIGN-working-context` for storage.
