---
id: TASKS-document-budget-cleanup
spec: SPEC-document-budget-cleanup
plan: PLAN-document-budget-cleanup
---

# Tasks for `SPEC-document-budget-cleanup`

## Implementation

- [ ] **Task 1**: Tighten `CAP-DLV-delivery-workflows` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`
  - _Requirements: AC-01_
  - **Verification**: Compare byte count, references and rule evidence per plan §6.
- [ ] **Task 2**: Tighten `CAP-DOCS-document-lookup` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md`
  - _Requirements: AC-01_
  - **Verification**: Compare byte count, references and rule evidence per plan §6.
- [ ] **Task 3**: Tighten `CAP-DOCS-document-model` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/documents/CAP-DOCS-document-model.md`
  - _Requirements: AC-01_
  - **Verification**: Compare byte count, references and rule evidence per plan §6.
- [ ] **Task 4**: Tighten `CAP-GOV-spec-rules` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md`
  - _Requirements: AC-01_
  - **Verification**: Compare byte count, references and rule evidence per plan §6.
- [ ] **Task 5**: Document exact ceilings on the three historical inventories.
  - **_Boundary**: `.devkit/config.toml`
  - _Requirements: AC-02_
  - **Verification**: Compare Git blobs and effective settings, then run hygiene and the project checks.
