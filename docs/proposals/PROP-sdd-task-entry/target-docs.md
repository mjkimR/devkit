---
id: PROP-sdd-task-entry-target
title: Target Living Spec Structure for PROP-sdd-task-entry
status: draft
proposal: PROP-sdd-task-entry
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/usecases/delivery/UC-route-development-intent.md
  - file: docs/development/reference/spec.md
---

# [Blueprint] PROP-sdd-task-entry: Run an explicit SDD task in an Adaptive project

## 1. System Capabilities Plan (docs/capabilities/)

In `CAP-DLV-project-policy`, revise Development approach inspection and
`CAP-DLV-project-policy#read-through-the-command`.

- **Read policy for the current task**. Replaces **Read through the command**. Agents MUST read
  policy through `devkit spec policy` and stop policy-dependent work on error. The command MUST consume
  the shared task resolution, distinguish an explicit task choice from the project default and
  preserve existing output for ordinary requests. Agents MUST NOT parse configuration directly.

In `CAP-DLV-delivery-workflows`, retain `CAP-DLV-delivery-workflows#one-definition-per-classification`
and move the mutation condition from Adaptive development applicability into a rule.

- **SDD lifecycle applicability**. WHEN a user explicitly starts a new task with `/spec`, the Host
  MUST apply SDD classification and the selected workflow's checks and approvals through delegation,
  handoff and resumption. The Host MUST identify missing prerequisites before the affected action.
  WHILE adaptive development applies to a task, direct and composed spec or proposal creation,
  acceptance and handoff MUST refuse before mutation with `SPEC_LIFECYCLE_INACTIVE` (exit 2).
  Inspection and checks for existing bound artifacts MUST remain available.

## 2. Use Cases Plan (docs/usecases/)

Extend `UC-route-development-intent` step 1 and the adaptive extension. Compare explicit `/spec`
with an ordinary request under the same adaptive default. Demonstrate an unavailable prerequisite,
a resumed SDD task and an unrelated adaptive task. Keep project adoption separate.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

Consume the shared choice in devkit-spec. Keep the adoption procedure in
`CAP-DLV-sdd-baseline-adoption#explicit-entry`. Assess any decision revision with the shared policy work.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Update the spec reference and bundle sources for task entry, policy inspection, recovery and
resumption. Test direct and composed refusals alongside successful delegated work.

## 5. System Before & After Comparison (Before & After)

The root check at `packages/devkit-spec/src/devkit_spec/features/policy/services/lifecycle.py:14`
would give way to a task check. The same repository could admit a selected SDD task and refuse an
unrelated adaptive task's SDD mutation.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Shared task choice belongs to the policy prerequisite. | `CAP-DLV-project-policy` owns SDD consumption. | Compare policy output with task selection. |
| Design | No separate algorithm beyond applying the shared choice. | `CAP-DLV-delivery-workflows` owns the mutation boundary. | Compare direct and composed commands. |
| Operations | No new service or recovery procedure. | `UC-route-development-intent` owns intake recovery. | Check missing assets leave the default intact. |
