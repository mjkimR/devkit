---
id: PROP-adaptive-task-entry-target
title: Target Living Spec Structure for PROP-adaptive-task-entry
status: draft
proposal: PROP-adaptive-task-entry
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] PROP-adaptive-task-entry: Run an explicit adaptive task in an SDD project

## 1. System Capabilities Plan (docs/capabilities/)

Amend `CAP-DLV-adaptive-development#approach-inspection` and `CAP-DLV-adaptive-development#inactive-entry`
(`docs/capabilities/delivery/CAP-DLV-adaptive-development.md:80-85`).

1. **Adaptive task selection**: Replaces **Approach inspection**. WHEN a user explicitly invokes
   `/adaptive-dev` for new work, the Host MUST request adaptive development through the common task policy
   before product actions, regardless of the project default. Follow-ups, delegated work and resume MUST
   use the original task choice. Selection MUST leave shared configuration unchanged.
2. **Conflicting task choice**: Replaces **Inactive entry**. IF the task already follows SDD or its
   identity cannot be resolved safely, THEN the Host MUST stop product actions, preserve existing work
   and explain how to resume the intended task or start separate work.

Preserve the unreadable-policy rule and the current-context, verification and landing obligations.

## 2. Use Cases Plan (docs/usecases/)

Revise `UC-advance-an-idea` step 2, alternative 2a and the SDD entry example
(`docs/usecases/delivery/UC-advance-an-idea.md:34,43-44,90-91`). Show a new explicit adaptive task
succeeding under the SDD default, a resumed batch recovering its own facts, and an existing SDD task
refusing conversion. Verify the next unrelated request still follows the default.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

Consume the shared policy from `PROP-task-approach-policy`. Keep the adaptive entry usable without
`devkit-spec` as required by `CAP-DLV-adaptive-development#independent-installation`.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Align the adaptive skill, pointer, package README and adaptive setup in `guides/INSTALL_GUIDE.md`.
Test projected guidance and installed consumers with both defaults and an invalid policy.

## 5. System Before & After Comparison (Before & After)

The shared setting currently blocks the example at entry. An explicit new request would reach verified
adaptive delivery while other tasks retain their own obligations.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Scope and statement owner | Verification |
| --- | --- | --- |
| Domain | The shared policy owns task selection. No separate domain model is introduced by the entry rules above. | Check both defaults against the common policy. |
| Design | The adaptive skill consumes the choice at entry (`SKILL.md:10-14` cited in the proposal). It adds no storage mechanism. | Exercise projected instructions and worker resume. |
| Operations | `UC-advance-an-idea` alternatives 2a and 2b own recovery guidance. No new service requires a runbook. | Check conflict and invalid-policy messages before any writes. |
