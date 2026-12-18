---
id: PROP-adaptive-task-entry-target
title: Target Living Spec Structure for PROP-adaptive-task-entry
status: draft
proposal: SPEC-adaptive-task-entry
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] PROP-adaptive-task-entry: Run an explicit adaptive task in an SDD project

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-DLV-adaptive-development`

1. **Adaptive task selection**: Replaces **Approach inspection**. WHEN starting new work, the Host
   MUST use the common task result before product actions, requesting `/adaptive-dev` for an explicit
   adaptive task under either project default and omitting the selector for ordinary intake.
2. **Conflicting task choice**: Replaces **Inactive entry**. IF the task is SDD or cannot be safely
   attributed to live adaptive work, THEN the adaptive entry MUST stop before product or context
   changes with guidance to recover the original task or start separate work.
3. **Adaptive task continuity**: WHEN delegating, following up, retrying or resuming an adaptive
   request, the Host MUST carry the unchanged task object through the common continuation check
   before further work.
4. **Unfinished task evidence**: WHEN checkpointing unfinished work, the Host MUST retain the
   original task reference with the matching goal and working source in In flight.
5. **Context ownership conflict**: IF the intended update would overwrite another task's current
   facts, THEN the Host MUST defer the write until ownership and the current contents agree.

Keep the existing rule IDs for both replacements. Revise the summary's decision ownership, scope,
Distribution and entry, and current-context explanation. Cite `ADR-task-approach` and
`CAP-DIST-sync-and-transactions#task-continuity`. Replace the configuration-change instruction
with task inspection and recovery. Preserve unreadable-policy handling, context structure, sequence
pointer lifetime and the existing verification tiers. Distinguish ending a sequence from completing
the request. Preserve the Host's goal pursuit and outcome checkpoint.

## 2. Use Cases Plan (docs/usecases/)

Revise `UC-advance-an-idea` steps 1–3, alternatives 2a–3a, postconditions, rule mapping and scenarios
1–3. Show explicit adaptive success under SDD, an interrupted batch with a changed source, refusal
to switch live work, policy errors and the next ordinary request following the project default.
Keep separate case coverage for independent SDD adoption.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

Apply `ADR-task-approach` within its existing scope. The [architecture inventory](../../../docs/materials/2026-12/20261218-adaptive-task-entry/entry.md)
shows unchanged deployment, package dependencies, project inspection and integration ownership.
No further decision or structural change is needed.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Update the adaptive bundle's skill description, entry, pointer, constitution, delegation and resume
references in source. Align its package README and the adaptive setup in `guides/INSTALL_GUIDE.md`.
Show explicit task use without setting a project default. Keep optional shared setup distinct from
asset selection and voluntary adoption. Exercise projected instructions and installed consumers
under the proposal's four verification cases.

## 5. System Before & After Comparison (Before & After)

The shared setting blocks the example at entry. Task resolution would let it reach verified adaptive
delivery while independent SDD work retained its original obligations.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Statement owner and maintenance | Verification |
| --- | --- | --- |
| Domain | `ADR-task-approach` and the glossary already distinguish the request from a batch or Unit. Reuse that identity unchanged. | Compare the first task with every assignment and resume. |
| Design | The adaptive skill consumes the distribution reference's existing task object. Record it in the existing free-form recovery notes. No parsed format, derived identity or kernel change. | Inspect projected entry and checkpoint guidance and run context checks. |
| Operations | The skill owns recovery steps for failed attribution and policy errors. Update the alternatives in `UC-advance-an-idea`. No separate service or incident routing. | Check error guidance and unchanged work on refusal. |
