---
id: TASKS-multi-query-search
spec: SPEC-multi-query-search
plan: PLAN-multi-query-search
---

# Implementation of `SPEC-multi-query-search`

## Wave 1

- [ ] [T-01] Add batch ranking and verify complete rankings, modes and evidence.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/search/services/index.py`, `packages/devkit-dist/src/devkit_dist/features/search/models/contracts.py`, `packages/devkit-dist/src/devkit_dist/features/search/__init__.py`, `packages/devkit-dist/tests/integration/features/search/test_search_many.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/search_
- [ ] [T-02] Capture the positional CLI compatibility baseline before changing the document command.
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_search.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_search.py_

## Wave 2

- [ ] [T-03] Connect the docs use case and command to the ranker, with policy and output tests.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/search.py`, `packages/devkit-docs/tests/integration/features/documents/test_multi_query.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_multi_query.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run devkit sync --check_
- [ ] [T-04] Verify the installed two-format exact-ID example against symptom and joined searches.
  - **_Boundary**: `packages/devkit-docs/tests/e2e/features/documents/test_search.py`
  - _Requirements: AC-04_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/e2e/features/documents/test_search.py_
  - _Exit-Check: just test-affected --base main --tier e2e_
- [ ] [T-05] Verify batch loads, freshness and no temporary memo writes including error paths.
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_search_memo.py`
  - _Requirements: AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_search_memo.py_
