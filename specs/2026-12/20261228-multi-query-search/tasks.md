---
id: TASKS-multi-query-search
spec: SPEC-multi-query-search
plan: PLAN-multi-query-search
---

# Implementation of `SPEC-multi-query-search`

## Wave 1

- [x] [T-01] Add batch ranking and verify complete rankings, modes and evidence.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/search/services/index.py`, `packages/devkit-dist/src/devkit_dist/features/search/models/contracts.py`, `packages/devkit-dist/src/devkit_dist/features/search/__init__.py`, `packages/devkit-dist/tests/integration/features/search/test_search_many.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-dist/tests/integration/features/search_
- [x] [T-02] Capture the positional CLI compatibility baseline before changing the document command.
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

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD 296f25ea1db66e79eccd366331db5e827614cacd, observed base e2adf635037e9d5a090fca9fea4e5fbfc00dbf57 (main). Tasks T-01, T-02.

1. T-01 changed search services/index.py, models/contracts.py, __init__.py and test_search_many.py.
   T-02 changed test_search.py. The real index digest stayed 8815ef8184f96a54200a27286e8e06775e911b0c.
   Emulated concurrent writers supplied individual returns. Union inspection cannot attribute a sibling edit.
2. No scope deviation. The two methods share a private ranking step to resolve the mode once.
3. Both pytest exits passed (77 tests), as did just lint-check and just check.
   just test-affected --base 296f25ea1db66e79eccd366331db5e827614cacd passed 7436 with 3 skips
   after using the release recipe's uv 0.12.8 instead of the host's 0.11.25, which failed 27 tests.
   No changed E2E files or carried failures. Full selective E2E belongs to wave 2.
4. No remaining issues or expected failures.
5. Release T-03, T-04 and T-05 with BatchSearchResult and the frozen positional baseline. No questions.
