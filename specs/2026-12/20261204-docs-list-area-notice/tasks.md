---
id: TASKS-docs-list-area-notice
spec: SPEC-docs-list-area-notice
plan: PLAN-docs-list-area-notice
---

# Task Breakdown: `SPEC-docs-list-area-notice` Notice when devkit docs list --area matches no area

## Phase 1: Implementation

- [ ] **Task 1.1**: `DOCS_LIST_AREA_NO_MATCH` notice in `devkit docs list`, with contract tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/base/errors.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/browse.py`, `packages/devkit-docs/tests/integration/features/documents/test_cli_documents.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/documents/test_cli_documents.py`
- [ ] **Task 1.2**: Contract text for the unmatched area
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run devkit rules check docs/capabilities/documents/CAP-DOCS-document-lookup.md`
