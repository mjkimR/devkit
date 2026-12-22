---
id: TASKS-document-content-graph
spec: SPEC-document-content-graph
plan: PLAN-document-content-graph
---

# Tasks for SPEC-document-content-graph

## Wave 1
- [ ] [T-01] Share UX readers and test marker and cell parsing
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/ux.py`, `packages/devkit-docs/src/devkit_docs/features/governance/services/ux.py`, `packages/devkit-docs/tests/unit/features/documents/test_ux_reader.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_ux_reader.py packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_links/tests packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_coverage/tests_
- [ ] [T-02] Project resolved content and test selection and gaps
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/content.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/content.py`, `packages/devkit-docs/tests/integration/features/documents/test_content.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_content.py_
- [ ] [T-03] Extend bounded Cypher and test vocabulary and evidence
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/cypher.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/cypher.py`, `packages/devkit-docs/tests/integration/features/documents/test_content_engine.py`, `packages/devkit-docs/tests/unit/features/documents/test_cypher.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_content_engine.py packages/devkit-docs/tests/unit/features/documents/test_cypher.py_
- [ ] [T-04] Group, page and bind matrix evidence with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/matrix.py`, `packages/devkit-docs/tests/unit/features/documents/test_matrix.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_matrix.py_
- [ ] [T-05] Wire lazy graph reads and compact CLI with regressions
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`, `packages/devkit-docs/tests/e2e/features/documents/test_graph.py`, `packages/devkit-docs/tests/unit/features/documents/test_graph.py`
  - _Requirements: AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/e2e/features/documents/test_graph.py packages/devkit-docs/tests/unit/features/documents/test_graph.py_
- [ ] [T-06] Exercise worked fixture and refresh parity
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_content_refresh.py`, `packages/devkit-docs/tests/e2e/features/documents/test_content_matrix.py`
  - _Requirements: AC-02, AC-03, AC-04, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_content_refresh.py packages/devkit-docs/tests/e2e/features/documents/test_content_matrix.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: just test-affected --base 6f63c4c0bb37602a5668beaf6f6254da8089396a_
  - _Exit-Check: just test-affected --base 6f63c4c0bb37602a5668beaf6f6254da8089396a --tier e2e_
- [ ] [T-07] Show item syntax and matrix discovery
  - **_Boundary**: `packages/devkit-docs/README.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/ux-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_ux_guidance.py`
  - _Requirements: AC-01, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_ux_guidance.py_
  - _Exit-Check: uv run devkit sync --check_
