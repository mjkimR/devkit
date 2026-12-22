---
id: TASKS-compact-document-graph-cli
spec: SPEC-compact-document-graph-cli
plan: PLAN-compact-document-graph-cli
---

# Task Breakdown: `SPEC-compact-document-graph-cli` Compact the document graph commands before their first release

- [x] **Task 1**: Compare two full projections, delete the baseline, reuse and check, and move the graph CLI tests to integration
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/models/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/`, `packages/devkit-docs/tests/`, `docs/designs/documents/DESIGN-document-graph-refresh/design.md` (scope extension: the entrypoint check refuses the deleted modules)
  - _Requirements: AC-08, AC-10_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/documents`
- [ ] **Task 2**: Share one page builder and open every handle kind with `graph detail`
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/models/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/`, `packages/devkit-docs/tests/`
  - _Requirements: AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents`
- [ ] **Task 3**: Page and regroup paths, report hidden documents and filtered seeds, shorten the text
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/`, `packages/devkit-docs/src/devkit_docs/features/documents/services/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py`, `packages/devkit-docs/tests/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-06, AC-07, AC-09_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents` and the AC-09 byte comparison
- [ ] **Task 4**: Lead the references with `refs` and `paths` and remove the baseline and check from them
  - **_Boundary**: `docs/development/reference/docs.md`, `docs/development/reference/gate.md`, `guides/INSTALL_GUIDE.md`, `packages/devkit-docs/README.md`
  - _Requirements: AC-05, AC-08_
  - **Verification**: `just lint-check`, `just check`, `uv run devkit rules check`, `just test-affected`, `just test-affected --tier e2e`
