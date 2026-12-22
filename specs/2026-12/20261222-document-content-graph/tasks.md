---
id: TASKS-document-content-graph
spec: SPEC-document-content-graph
plan: PLAN-document-content-graph
---

# Tasks for SPEC-document-content-graph

## Wave 1
- [x] [T-01] Share UX readers and test marker and cell parsing
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/ux.py`, `packages/devkit-docs/src/devkit_docs/features/documents/__init__.py`, `packages/devkit-docs/src/devkit_docs/features/governance/services/ux.py`, `packages/devkit-docs/tests/unit/features/documents/test_ux_reader.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_ux_reader.py packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_links/tests packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_coverage/tests_
- [x] [T-02] Project resolved content and test selection and gaps
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/content.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/content.py`, `packages/devkit-docs/tests/integration/features/documents/test_content.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_content.py_
- [x] [T-03] Extend bounded Cypher and test vocabulary and evidence
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/cypher.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/cypher.py`, `packages/devkit-docs/tests/integration/features/documents/test_content_engine.py`, `packages/devkit-docs/tests/unit/features/documents/test_cypher.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_content_engine.py packages/devkit-docs/tests/unit/features/documents/test_cypher.py_
- [x] [T-04] Group, page and bind matrix evidence with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/matrix.py`, `packages/devkit-docs/tests/unit/features/documents/test_matrix.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_matrix.py_
- [x] [T-05] Wire lazy graph reads and compact CLI with regressions
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`, `packages/devkit-docs/tests/e2e/features/documents/test_graph.py`, `packages/devkit-docs/tests/unit/features/documents/test_graph.py`
  - _Requirements: AC-03, AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/e2e/features/documents/test_graph.py packages/devkit-docs/tests/unit/features/documents/test_graph.py_
- [x] [T-06] Exercise worked fixture and refresh parity
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_content_refresh.py`, `packages/devkit-docs/tests/e2e/features/documents/test_content_matrix.py`
  - _Requirements: AC-02, AC-03, AC-04, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_content_refresh.py packages/devkit-docs/tests/e2e/features/documents/test_content_matrix.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: just test-affected --base 6f63c4c0bb37602a5668beaf6f6254da8089396a_
  - _Exit-Check: just test-affected --base 6f63c4c0bb37602a5668beaf6f6254da8089396a --tier e2e_
- [x] [T-07] Show item syntax and matrix discovery
  - **_Boundary**: `packages/devkit-docs/README.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/ux-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_ux_guidance.py`
  - _Requirements: AC-01, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_ux_guidance.py_
  - _Exit-Check: uv run devkit sync --check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD b43df5012e7ff0da5a6bb02f93a6a792603240ae. Observed base 6f63c4c0bb37602a5668beaf6f6254da8089396a.
Tasks T-01, T-02, T-03, T-04, T-05, T-06, T-07.

1. All seven leaf returns matched the declared files. T-07 also produced `.devkit/installation.json` (sync output).
   HEAD and the index stayed fixed. Inspection of the combined paths cannot attribute a sibling edit.
2. To satisfy RULE-architecture, T-01 re-exports the reader in `packages/devkit-docs/src/devkit_docs/features/documents/__init__.py`
   and T-02 projects in `packages/devkit-docs/src/devkit_docs/features/documents/services/content.py` instead of a repository.
   T-03 keeps RELATIONS citation-only for cache validation and exposes ALL_RELATIONS for discovery.
   T-05 uses compact source IDs for the join key to avoid repeating paths in detail. Physical identity
   keeps alias-disambiguated seeds distinct.
3. All listed exits passed on the combined tree. Reader and governance 62, projection 5, engine and parser 100,
   matrix 7, graph CLI and unit 29, parity 9, guidance 5. Lint, types, sync and working-tree rules passed.
   Affected unit/integration 4670 passed and e2e 159 passed. No skipped exits.
4. No open issue or carried failure.
5. Ready for independent review and the single worked comparison. No question.

### Wave 1 / attempt 2 — green

Starting HEAD 0fd14d3e9a59fd66a016594701e9ac26c5240ec6. Observed base 6f63c4c0bb37602a5668beaf6f6254da8089396a.
Tasks T-01, T-02, T-03, T-04, T-05, T-06, T-07.

1. T-01 services/ux.py marks complete pairs. T-02 services/content.py binds those pairs only.
   T-04 services/matrix.py distinguishes reserved key names and ambiguous physical paths.
   T-06 test_content_matrix.py adds four failing-then-passing cases for review-01.
2. No additional scope or contract changes. Code and tests repaired by the orchestrator after review.
3. All declared exits repeated. 221 focused tests, 4670 affected unit/integration and 163 E2E passed.
   Lint, types, sync and working-tree rules passed. No skipped checks.
4. All three review conditions reproduced and cleared. No carried failures.
5. Ready for reverify and reconciliation. No question.
