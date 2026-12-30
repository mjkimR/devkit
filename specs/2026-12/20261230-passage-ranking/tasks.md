---
id: TASKS-passage-ranking
spec: SPEC-passage-ranking
plan: PLAN-passage-ranking
---

# Task Breakdown for `SPEC-passage-ranking`

## Phase 1: Implementation

- [x] **Task 1**: Extend SearchIndex with optional hybrid score boosts before voting and test distinct member ranks
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/search/`, `packages/devkit-dist/tests/integration/features/search/`
  - _Requirements: AC-01, AC-02_
  - **Verification**: Run the dist search tests.

- [x] **Task 2**: Add passage ordering to scoped document search with regression tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/`, `docs/behavior/capabilities/documents/CAP-DOCS-document-search.md`, `docs/behavior/capabilities/search/CAP-SRCH-document-search.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: Run the document search and multi-query tests, compare ranks and run `just test-affected`.
