---
id: TASKS-document-graph-query
spec: SPEC-document-graph-query
plan: PLAN-document-graph-query
---

# Tasks for `SPEC-document-graph-query`

## Wave 1
- [x] [T-01] Define typed graph records, published properties and shared limits with model tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/graph.py`, `packages/devkit-docs/tests/unit/features/documents/test_graph.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_graph.py_
- [x] [T-02] Declare the optional engine and enable it for workspace tests with load coverage
  - **_Boundary**: `packages/devkit-docs/pyproject.toml`, `pyproject.toml`, `packages/devkit-docs/tests/integration/features/documents/test_graph_extra.py`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_extra.py_

## Wave 2
- [x] [T-03] Project indexed citations and decision evidence with parity fixtures
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_projection.py`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_projection.py_
- [x] [T-04] Group and page evidence and trace paths with cycle and overflow tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/graph.py`, `packages/devkit-docs/tests/unit/features/documents/test_graph_paths.py`
  - _Requirements: AC-03, AC-04_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_graph_paths.py_
- [x] [T-05] Parse and validate one read-only parameterized statement with rejection fixtures
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/cypher.py`, `packages/devkit-docs/tests/unit/features/documents/test_cypher.py`
  - _Requirements: AC-05_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents/test_cypher.py_
- [x] [T-06] Execute privately with cancellation and bounded rows, test engine behavior and isolation
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/cypher.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_engine.py`
  - _Requirements: AC-05, AC-06_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_engine.py_
- [x] [T-07] Connect the documents use case, discoverable schema and CLI with end-to-end checks
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`, `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/tests/e2e/features/documents/test_graph.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/e2e/features/documents/test_graph.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 7c0a004bd3778ba02e9ef5a41ffdbdac5f81b02f_
  - _Exit-Check: uv run devkit rules check --staged_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `3c8b6788b14c5e0d35272c50231b404674890240`, observed base `7c0a004bd3778ba02e9ef5a41ffdbdac5f81b02f`, tasks T-01, T-02.

1. T-01 and T-02 match their file lists. The orchestrator generated `uv.lock` for T-02.
2. No deviations. Codex emulation allowed checking the union against HEAD and index, without per-writer attribution.
3. Both exits passed (3 model and 2 extra tests), as did lint, type checks, rules and affected unit/integration (full fallback, 9267 passed and 4 skipped). No E2E file changed.
4. No open issues or expected failures.
5. Release Wave 2 using models.graph and the installed extra. No questions.

### Wave 2 / attempt 1 — green

Starting HEAD `01f504300eb81b329c608fea543e7f98df2ca7da`, observed base `7c0a004bd3778ba02e9ef5a41ffdbdac5f81b02f`, tasks T-03, T-04, T-05, T-06, T-07.

1. T-03 through T-07 match their declared files. The orchestrator also updated the approved `docs/development/reference/docs.md` for T-07 so the code catalog test could verify both new engine errors.
2. Namespace selection moved to the use case to respect layer direction. A private child response file keeps stdout with the adapter. Reject embedded NULs that GraphQLite silently shortens. The discovery range example starts from a bound decision and uses two hops since the heavily cited model can exceed the deadline even with LIMIT. Three hops remain supported. The union check cannot attribute a sibling edit on this emulated host.
3. Tree be6790e93660 passed all 124 task tests, staged rules, lint and types. Both affected tiers ran in full (9373 passed, 4 skipped and 483 E2E passed, 12 skipped). Both schema examples returned repository rows. No-extra installation retained list, resolve, refs, schema, paths and detail and refused query with the install remedy. Three in-memory viewer cases from formal.test.ts:74–101 matched typed and prose references and excluded provenance.
4. No expected failures or deferred work. Budget refusals are intentional even on low-output queries.
5. Release for independent review, including the single walkthrough. No questions.

### Wave 2 / attempt 2 — green

Starting HEAD `92e0580b6ebe7bce10eaf81b26ae5611cd0afa39`, observed base `7c0a004bd3778ba02e9ef5a41ffdbdac5f81b02f`, tasks T-03, T-04, T-05, T-06, T-07.

1. T-03 supplies a read-only index reader in repositories/graph.py. T-04 keeps the physical seed in services/graph.py. T-07 passes the path in usecases/graph.py, numbers hops in cli/graph.py and covers both findings in the E2E graph test. T-05 and T-06 unchanged.
2. Text paths now reference response-local hop numbers to reduce repetition. The grouped hop carries its full handle and JSON still uses full handles throughout.
3. Three failing E2E regressions passed after repair. Tree 8727fae0dfa7 passed all 127 task tests, lint, types, staged rules, isolated no-extra checks and both full affected tiers (9373 unit/integration passed, 4 skipped and 486 E2E passed, 12 skipped).
4. No remaining issue or expected failure.
5. Reverify both review findings. The walkthrough remains a single evaluation.
