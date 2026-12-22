---
id: TASKS-document-graph-refresh
spec: SPEC-document-graph-refresh
plan: PLAN-document-graph-refresh
---


# Task Breakdown: `SPEC-document-graph-refresh` Refresh document relationships from Git changes

## Wave 1
- [ ] [T-01] Capture Git and working inputs without writes
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_inputs.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_inputs.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_inputs.py_
- [ ] [T-02] Publish and validate the disposable baseline
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_cache.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_cache.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_cache.py_
- [ ] [T-03] Reproject affected sources from captured text
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/config.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_projection.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_reuse.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_reuse.py_
- [ ] [T-04] Pair and page transitions and occurrence evidence
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/graph_changes.py`, `packages/devkit-docs/tests/unit/features/documents/test_graph_changes.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_graph_changes.py_

## Wave 2
- [ ] [T-05] Expose comparisons and independent checks through the graph CLI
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
