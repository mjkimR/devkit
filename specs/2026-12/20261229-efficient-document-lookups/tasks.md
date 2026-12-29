---
id: TASKS-efficient-document-lookups
spec: SPEC-efficient-document-lookups
plan: PLAN-efficient-document-lookups
---

# Task Breakdown: `SPEC-efficient-document-lookups` Reduce CLI calls and repeated evidence in document lookups

## Implementation

- [x] **Task 1**: Validate ordered input and render grouped outcomes, with unit tests.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/batch.py`, `packages/devkit-docs/tests/unit/features/documents/test_batch.py`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents/test_batch.py`
- [x] **Task 2**: Batch choices with standalone evidence and fresh namespace selection, including CLI tests.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/choices.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/owners.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/choices.py` (scope extension: Pass captured namespace names into the index for AC-01), `packages/devkit-docs/src/devkit_docs/features/documents/services/namespaces.py` (scope extension: Reuse namespace conflict validation before the AC-02 read), `packages/devkit-docs/tests/integration/features/documents/test_choices.py`, `packages/devkit-docs/tests/e2e/features/documents/test_choices.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-docs/tests -k choices`
- [x] **Task 3**: Batch ordinary traversals, verify visibility, limits, freshness and recovery, then replay both workloads.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph.py`, `packages/devkit-docs/tests/e2e/features/documents/test_graph.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests -k graph` and the installed CLI replay in `MAT-lookup-replay`.
