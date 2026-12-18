---
id: PROP-adaptive-parallel-exploration-target
title: Target Living Spec Structure for PROP-adaptive-parallel-exploration
status: draft
proposal: PROP-adaptive-parallel-exploration
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] PROP-adaptive-parallel-exploration: Target Living Spec Structure for Compare competing approaches in adaptive development

## 1. System Capabilities Plan (docs/capabilities/)

Add to `CAP-DLV-adaptive-development` alongside `CAP-DLV-adaptive-development#coordinator-led-delegation`.

- **Competing trials**. WHEN the Host compares alternative solutions, it MUST establish a common baseline,
  workload, constraints and selection criteria, bound each trial's effort and reserve capacity for verification.
  It MAY stop or redirect a trial on new evidence while preserving ownership through recovery.
- **Independent comparison**. BEFORE selecting a competing result, the Host MUST obtain independent evidence
  on comparable inputs for the exact candidates under consideration. It MUST treat a combination as a new
  candidate and retain the verified baseline if none qualifies.

Keep `CAP-DLV-adaptive-development#writer-isolation`, `CAP-DLV-adaptive-development#task-check-tier`,
`CAP-DLV-adaptive-development#batch-check-tier` and `CAP-DLV-adaptive-development#batch-recovery` in force.

## 2. Use Cases Plan (docs/usecases/)

Extend `UC-advance-an-idea` step 5 with competing trials. Show early cancellation, incomparable results,
independent reproduction, serial fallback and resumption with a dirty worktree. Verify only selected
changes reach the combined batch and no failed candidate displaces the baseline.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

Keep `CAP-DLV-adaptive-development#hub-only-collaboration` for direct coordination. `ADR-adaptive-kernel-recast`
excludes leads (`docs/decisions/2026-12/20261210-adaptive-kernel-recast.md:50-51`). If the spike favors
leads, draft a superseding decision in Planning and update the targets, rule and use case before acceptance.
Limit any delegation to the assigned trial, retain Host control of integration and support direct fallback.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Update adaptive development delegation guidance and its tests. No new CLI or shared scheduling service.

## 5. System Before & After Comparison (Before & After)

Direct assignments return to the Host (`CAP-DLV-adaptive-development#hub-only-collaboration`, line 107).
The Host would also compare alternatives, redirect resources and independently verify the selection.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Scope and source | Owner and verification |
| --- | --- | --- |
| Domain | Trial selection adds no persisted domain entity. `CAP-DLV-adaptive-development` lines 91–97 govern evidence. | Keep evidence terms and check the comparison examples. |
| Design | `CAP-DLV-adaptive-development` lines 102–116 govern delegation. | The capability owns selection rules. Replay both coordination options before choosing. |
| Operations | `CAP-DLV-adaptive-development` lines 168–170 retain Host recovery duties. | Exercise interruption and preserved ownership without a new operational service. |
