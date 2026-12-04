---
id: TASKS-evidence-area-notice
spec: SPEC-evidence-area-notice
plan: PLAN-evidence-area-notice
---

# Task Breakdown: `SPEC-evidence-area-notice` Notice when devkit docs evidence --area matches no capability

## Phase 1: Implementation

- [x] **Task 1.1**: `EVIDENCE_AREA_NO_MATCH` notice in the evidence report, with contract tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/models/errors.py`, `packages/devkit-docs/src/devkit_docs/features/evidence/usecases/report.py`, `packages/devkit-docs/tests/integration/features/evidence/test_report.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/evidence/test_report.py`
- [x] **Task 1.2**: Contract text for the unmatched area
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run devkit rules check docs/capabilities/documents/CAP-DOCS-contract-evidence.md`
