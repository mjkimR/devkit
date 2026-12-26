---
id: TASKS-incomplete-document-scan
spec: SPEC-incomplete-document-scan
plan: PLAN-incomplete-document-scan
---

# [TASKS-incomplete-document-scan] Document discovery checks and repair

- [x] **Task 1**: Reproduce denied enumeration in the CLI and pin preserved results.
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_scan.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/documents/test_scan.py`
- [x] **Task 2**: Retain traversal problems and surface them within the selected scope.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/browse.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/owners.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/choices.py`, `packages/devkit-docs/tests/integration/features/documents/test_scan.py`, `docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: Repeat Task 1 and run `just test-affected`.
