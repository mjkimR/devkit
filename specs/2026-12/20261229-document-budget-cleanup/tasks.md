---
id: TASKS-document-budget-cleanup
spec: SPEC-document-budget-cleanup
plan: PLAN-document-budget-cleanup
---

# Tasks for `SPEC-document-budget-cleanup`

## Wave 1

- [ ] [T-01] Tighten `CAP-DLV-delivery-workflows` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md_
- [ ] [T-02] Tighten `CAP-DOCS-document-lookup` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md_
- [ ] [T-03] Tighten `CAP-DOCS-document-model` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/documents/CAP-DOCS-document-model.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/behavior/capabilities/documents/CAP-DOCS-document-model.md_
- [ ] [T-04] Tighten `CAP-GOV-spec-rules` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md_
  - _Exit-Check: uv run devkit rules check -p hygiene_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main --tier all_
