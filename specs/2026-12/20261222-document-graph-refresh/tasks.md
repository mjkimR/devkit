---
id: TASKS-document-graph-refresh
spec: SPEC-document-graph-refresh
plan: PLAN-document-graph-refresh
---


# Task Breakdown: `SPEC-document-graph-refresh` Refresh document relationships from Git changes

## Wave 1
- [x] [T-01] Capture Git and working inputs without writes
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_inputs.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_inputs.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_inputs.py_
- [x] [T-02] Publish and validate the disposable baseline
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_cache.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_cache.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_cache.py_
- [x] [T-03] Reproject affected sources from captured text
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/config.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_projection.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_reuse.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_reuse.py_
- [x] [T-04] Pair and page transitions and occurrence evidence
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/graph_changes.py`, `packages/devkit-docs/tests/unit/features/documents/test_graph_changes.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_graph_changes.py_

## Wave 2
- [x] [T-05] Expose comparisons and independent checks through the graph CLI
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph_changes.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`, `packages/devkit-docs/tests/e2e/features/documents/test_graph_changes.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: T-01, T-02, T-03, T-04_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/e2e/features/documents/test_graph_changes.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run devkit sync --check_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: just test-affected --base 8da919a309e3249d650b1131b827b5ed23cc13c8_
  - _Exit-Check: just test-affected --base 8da919a309e3249d650b1131b827b5ed23cc13c8 --tier e2e_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD 6afc38df0b594004368cf2f1f6b910f647f43600, observed base 8da919a309e3249d650b1131b827b5ed23cc13c8, tasks T-01, T-02, T-03, T-04.

1. T-01 through T-04 changed their listed files. The orchestrator added the capture diagnostic to `docs/development/reference/docs.md` with T-01 so the documented-code check covers it.
2. The architecture test rejected a repository import of namespace services. T-03 now accepts the existing resolver and validator from the caller. The four emulated implementers had disjoint assignments. Union inspection cannot attribute sibling edits. Two automatic T-02 patch backups matched the source and test, and were preserved in ignored scratch.
3. All four pytest exits passed (51). `just lint-check`, `just check` and `just test-affected --base 6afc38df0b594004368cf2f1f6b910f647f43600` passed (4548). No E2E files changed.
4. No outstanding problems or expected failures.
5. Release projection and grouping interfaces to T-05.

### Wave 2 / attempt 1 — green

Starting HEAD 797c4eba05ac89f5177b385179bade66553ba746, observed base 8da919a309e3249d650b1131b827b5ed23cc13c8, tasks T-05.

1. T-05 changed its three files. The orchestrator recorded changed-input and mismatch recovery in `docs/development/reference/docs.md` to satisfy the documented-code test.
2. A distinct `DOCS_GRAPH_CHANGED` makes a retryable input race distinguishable from a persistent read failure. One emulated implementer wrote the three assigned files, checked against the Git paths and index.
3. All five pytest exits passed (66). `just lint-check`, `just check`, `uv run devkit sync --check`, `uv run devkit rules check` (23), `just test-affected --base 8da919a309e3249d650b1131b827b5ed23cc13c8` (4548) and the same with `--tier e2e` (144) passed.
4. No outstanding problems or expected failures.
5. Ready for independent verification.

### Wave 1 / attempt 2 — green

Starting HEAD bca644582886f3a36d3653aa940d3e6db0c2e283, observed base 8da919a309e3249d650b1131b827b5ed23cc13c8, tasks T-01, T-02, T-03, T-04.

1. T-01 graph_inputs.py and test_graph_inputs.py compare Git statuses for intent-to-add. T-04 graph_changes.py and test_graph_changes.py rank a partial repair below a true loss. T-02 and T-03 unchanged.
2. The review probe exposed a missing-document to missing-rule transition. The Git fixture also confirmed path-only comparison hid intent-to-add on a previously tracked file. The implementer repaired both within their original tasks.
3. Three added regressions failed before repair. All four focused exits now pass (54), plus lint, types and 4543 affected tests since the starting HEAD. No E2E file changed.
4. No outstanding problems or expected failures.
5. Release projection and grouping interfaces to T-05.

### Wave 2 / attempt 2 — green

Starting HEAD 3e67c825c586ee5cad688a83b3fda4c783e38a5b, observed base 8da919a309e3249d650b1131b827b5ed23cc13c8, tasks T-05.

1. No T-05 source changes. Repeated all exits with repaired T-01 and T-04.
2. The earlier wave 2 handoff was stale following prerequisite repairs.
3. All five pytest exits passed (69). `just lint-check`, `just check`, `uv run devkit sync --check`, `uv run devkit rules check` (23), `just test-affected --base 8da919a309e3249d650b1131b827b5ed23cc13c8` (4551) and the same with `--tier e2e` (144) passed.
4. No outstanding problems or expected failures.
5. Ready for independent verification.
