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

- [x] [T-03] Connect the docs use case and command to the ranker, with policy and output tests.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/search.py`, `packages/devkit-docs/tests/integration/features/documents/test_multi_query.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/features/documents/test_multi_query.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run devkit sync --check_
- [x] [T-04] Verify the installed two-format exact-ID example against symptom and joined searches.
  - **_Boundary**: `packages/devkit-docs/tests/e2e/features/documents/test_search.py`
  - _Requirements: AC-04_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/e2e/features/documents/test_search.py_
  - _Exit-Check: just test-affected --base main --tier e2e_
- [x] [T-05] Verify batch loads, freshness and no temporary memo writes including error paths.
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

### Wave 2 / attempt 1 — green

Starting HEAD 55060789877dff57bf04909e9788c0f4c9f64e0a, observed base e2adf635037e9d5a090fca9fea4e5fbfc00dbf57 (main). Tasks T-03, T-04, T-05.

1. T-03 changed usecases/search.py, cli/search.py and test_multi_query.py in devkit-docs.
   T-04 added e2e/features/documents/test_search.py. T-05 added test_search_memo.py.
   Real index digest 34aa347d5685178c958ae718b6ccca6f6d012173 unchanged. The admitted union matched
   the emulated writers' reports, without independent attribution inside that union.
2. No scope deviation. The orchestrator ran T-04 once the command became available.
3. All pytest exits passed together (115 tests), plus 35 playbook cases. just lint-check,
   just check, uv run devkit rules check, uv run devkit sync --check and offline wheel builds passed.
   just test-affected --base main passed 7483 with 3 skips. --tier e2e passed 130.
   All nine labeled rankings matched. The symptom target ranked first with contributions
   (2, 1) and (3, 1). The six-query median was 13.71 ms shared and 57.17 ms separate.
4. No open issues, expected failures or deferred work.
5. Release for whole-spec review. No questions.
