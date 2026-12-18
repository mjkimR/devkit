---
id: PROP-task-approach-policy-target
title: Target Living Spec Structure for PROP-task-approach-policy
status: draft
proposal: PROP-task-approach-policy
created_at: 2026-12-18
targets:
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/steering/glossary.md
  - file: docs/development/reference/distribution.md
---

# [Blueprint] PROP-task-approach-policy: Resolve one development approach per task

## 1. System Capabilities Plan (docs/capabilities/)

Extend `CAP-DIST-sync-and-transactions` § Shared development approach
(`docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md:669-686`). Preserve the shared parser,
snapshot semantics, configuration errors and source reporting. Add the following rule drafts.

1. **New task default**: WHEN a new task starts without an explicit approach, the resolver MUST select the
   validated project default.
2. **Explicit task choice**: WHEN a new task specifies an approach, the resolver MUST select that approach
   for that task alone.
3. **Task continuity**: WHEN a caller continues, delegates or resumes a task, the resolver MUST retain the
   approach selected at intake.
4. **Unresolved continuation**: IF a continuation has missing, ambiguous or conflicting task evidence,
   THEN the resolver MUST report the unresolved choice before any policy-dependent write.
5. **Task inspection**: WHEN inspecting an identified task, devkit MUST distinguish the effective approach
   and its origin from the project default and its source.
6. **Configuration isolation**: Task selection MUST leave project and local configuration unchanged.

Test these rules in the dist-only project integration suite alongside
`packages/devkit-dist/tests/integration/features/project/test_development.py`.

## 2. Use Cases Plan (docs/usecases/)

Workflow entry scenarios belong to the consumers. The shared policy supplies their selection and inspection
matrix without prescribing an SDD or adaptive lifecycle.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

Preserve shared ownership and independent checks in `ADR-adaptive-development-and-research`
(`docs/decisions/2026-11/20261102-adaptive-development-and-research.md:72-80`). During Planning, assess
whether task selection requires a narrow successor decision once the evidence mechanism is known.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Clarify the Development approach entry in `docs/steering/glossary.md:60`. In
`docs/development/reference/distribution.md:62` and §3, show how task inspection differs from the unchanged
`devkit config show` project result, including a conflicting continuation and its recovery.

## 5. System Before & After Comparison (Before & After)

Today the shared reader returns one project value and its source
(`packages/devkit-dist/src/devkit_dist/features/project/models/development.py:15-33`). Afterward an SDD
default can coexist with an adaptive task whose explicit choice remains visible on resume. A second task
can independently inherit SDD.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Development approach in the glossary | `CAP-DIST-sync-and-transactions` owns the distinction | Update the definition and verify both defaults. |
| Design | Shared resolution in `CAP-DIST-sync-and-transactions` | devkit-dist project feature owns selection | Verify interleaved tasks and resumption without workflow packages. |
| Operations | No separate operational procedure for read-only inspection | Distribution reference §3 owns recovery examples | Show a caller identifying the correct task after a conflict. |
