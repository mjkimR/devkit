---
id: TASKS-document-graph-query
spec: SPEC-document-graph-query
plan: PLAN-document-graph-query
---

# Tasks for `SPEC-document-graph-query`

## Wave 1
- [ ] [T-01] Define typed graph records, published properties and shared limits with model tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/graph.py`, `packages/devkit-docs/tests/unit/features/documents/test_graph.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_graph.py_
- [ ] [T-02] Declare the optional engine and enable it for workspace tests with load coverage
  - **_Boundary**: `packages/devkit-docs/pyproject.toml`, `pyproject.toml`, `packages/devkit-docs/tests/integration/features/documents/test_graph_extra.py`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_extra.py_

## Wave 2
- [ ] [T-03] Project indexed citations and decision evidence with parity fixtures
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_projection.py`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_projection.py_
- [ ] [T-04] Group and page evidence and trace paths with cycle and overflow tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/graph.py`, `packages/devkit-docs/tests/unit/features/documents/test_graph_paths.py`
  - _Requirements: AC-03, AC-04_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_graph_paths.py_
- [ ] [T-05] Parse and validate one read-only parameterized statement with rejection fixtures
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/cypher.py`, `packages/devkit-docs/tests/unit/features/documents/test_cypher.py`
  - _Requirements: AC-05_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_cypher.py_
- [ ] [T-06] Execute privately with cancellation and bounded rows, test engine behavior and isolation
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/cypher.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_engine.py`
  - _Requirements: AC-05, AC-06_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_engine.py_
- [ ] [T-07] Connect the documents use case, discoverable schema and CLI with end-to-end checks
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`, `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/tests/e2e/features/documents/test_graph.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/e2e/features/documents/test_graph.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 7c0a004bd3778ba02e9ef5a41ffdbdac5f81b02f_
  - _Exit-Check: uv run devkit rules check --staged_

## Wave handoffs
