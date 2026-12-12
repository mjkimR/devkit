---
id: TASKS-dispatch-alpha
spec: SPEC-dispatch-alpha
plan: PLAN-dispatch-alpha
---

# Task Breakdown for `SPEC-dispatch-alpha`

## Wave 1

- [x] [T-01] Define and test the shared dispatch types for the independent feature
  - **_Boundary**: `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/__init__.py`, `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/models.py`, `extensions/devkit-dispatch/tests/unit/features/dispatch/test_models.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest extensions/devkit-dispatch/tests/unit/features/dispatch/test_models.py_
- [x] [T-02] Validate bounded PNGs and collect private evidence with adversarial filesystem tests
  - **_Boundary**: `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/repositories/artifacts.py`, `extensions/devkit-dispatch/tests/integration/features/dispatch/test_artifacts.py`
  - _Requirements: AC-02, AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest extensions/devkit-dispatch/tests/integration/features/dispatch/test_artifacts.py_
- [x] [T-03] Implement the packaged Node protocol and exercise it with a simulated runtime
  - **_Boundary**: `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/repositories/bridge.mjs`, `extensions/devkit-dispatch/tests/integration/features/dispatch/test_bridge.py`, `extensions/devkit-dispatch/tests/support/dispatchsupport/runtime.mjs`
  - _Requirements: AC-01, AC-03, AC-05, AC-06, AC-07_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest extensions/devkit-dispatch/tests/integration/features/dispatch/test_bridge.py_

## Wave 2

- [x] [T-04] Validate jobs and selectors and bind trusted installed launchers
  - **_Boundary**: `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/repositories/config.py`, `extensions/devkit-dispatch/tests/integration/features/dispatch/test_config.py`
  - _Requirements: AC-01, AC-02, AC-05_
  - _Depends-On: T-01, T-02, T-03_
  - _Exit-Check: uv run pytest extensions/devkit-dispatch/tests/integration/features/dispatch/test_config.py_
- [x] [T-05] Publish atomic records and enforce session ownership, stop and recovery
  - **_Boundary**: `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/repositories/state.py`, `extensions/devkit-dispatch/tests/integration/features/dispatch/test_state.py`
  - _Requirements: AC-03, AC-04, AC-05, AC-07_
  - _Depends-On: T-01, T-02, T-03_
  - _Exit-Check: uv run pytest extensions/devkit-dispatch/tests/integration/features/dispatch/test_state.py_
- [x] [T-06] Supervise bounded bridge I/O, cancellation and checkpointing callbacks
  - **_Boundary**: `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/repositories/process.py`, `extensions/devkit-dispatch/tests/integration/features/dispatch/test_process.py`
  - _Requirements: AC-03, AC-04, AC-05, AC-06, AC-07_
  - _Depends-On: T-01, T-02, T-03_
  - _Exit-Check: uv run pytest extensions/devkit-dispatch/tests/integration/features/dispatch/test_process.py_
- [x] [T-07] Coordinate assignments and lifecycle and verify outcomes
  - **_Boundary**: `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/repositories/__init__.py`, `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/usecases.py`, `extensions/devkit-dispatch/tests/unit/features/dispatch/test_usecases.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - _Depends-On: T-01, T-02, T-03_
  - _Exit-Check: uv run pytest extensions/devkit-dispatch/tests/unit/features/dispatch/test_usecases.py_
- [x] [T-08] Mount the CLI, format results and test the command boundary
  - **_Boundary**: `extensions/devkit-dispatch/src/devkit_dispatch/features/dispatch/cli.py`, `extensions/devkit-dispatch/pyproject.toml`, `extensions/devkit-dispatch/tests/unit/features/dispatch/test_cli.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-07_
  - _Depends-On: T-01, T-02, T-03_
  - _Exit-Check: uv run pytest extensions/devkit-dispatch/tests/unit/features/dispatch/test_cli.py_
- [x] [T-09] Prove the installed public command with isolated synthetic launchers
  - **_Boundary**: `extensions/devkit-dispatch/tests/e2e/features/dispatch/`, `extensions/devkit-dispatch/tests/support/dispatchsupport/peer.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - _Depends-On: T-01, T-02, T-03_
  - _Exit-Check: uv run pytest extensions/devkit-dispatch/tests/e2e/features/dispatch/_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: uv run devkit sync --check_
  - _Exit-Check: just test-affected --base main_
  - _Exit-Check: just test-affected --base main --tier e2e_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `92d20098077d82b10a367c1ece31d4d6a083f578`, observed base `79d4ec1b6d852d0dd3698b128ace715f76cdd464`.
Tasks T-01, T-02, T-03.

1. T-01 added __init__.py, models.py and test_models.py. T-02 added artifacts.py and test_artifacts.py.
   T-03 added bridge.mjs, runtime.mjs and test_bridge.py. The orchestrator registered dispatch without
   edges in .devkit/architecture.toml and detailed the interfaces in plan.md.
2. The graph reserves .devkit for the orchestrator. No tracked sync outputs. Emulated scope checks
   matched the union of paths and unchanged index but cannot attribute a sibling edit.
3. All three declared exits passed (47 tests). Lint, type checks, working-tree rules and sync passed.
   Affected tests since the starting HEAD selected full unit and integration coverage (8905 passed,
   4 skipped). No E2E files changed. The isolated real runtime and Pi adapter accepted synthetic turns.
4. No carried failures or omissions. Live providers remain outside scope.
5. Release the shared contracts to Wave 2. No questions.

### Wave 2 / attempt 1 — green

Starting HEAD `4aed32b87b9df766ee9d7017ef1ef348ba4fb54f`, observed base `79d4ec1b6d852d0dd3698b128ace715f76cdd464`.
Tasks T-04, T-05, T-06, T-07, T-08, T-09.

1. T-04 added config.py and test_config.py. T-05 added state.py and test_state.py. T-06 added
   process.py and test_process.py. T-07 added repositories/__init__.py, usecases.py and test_usecases.py.
   T-08 added cli.py, test_cli.py and modified pyproject.toml. T-09 added test_dispatch.py and peer.py.
2. The orchestrator refreshed plugin registration before running E2E. No sync outputs or omissions.
   Emulated isolation checked the combined paths and unchanged index without individual writer attribution.
   Allow 16 MiB per bridge line to admit 8 MiB inline bytes. Bound inflated PNG scanlines to 64 MiB.
3. Both waves' exits passed. All 183 focused tests passed. Lint, types, working-tree rules and sync clean.
   Full affected suites against main passed (9032 unit/integration, 4 skipped, 454 E2E, 12 skipped).
   Installed wheel with no Node returned DISPATCH_SETUP and supported inspection and help. With Node
   22.23.4, acpx 0.24.0 and pi-acp 0.0.36, isolated comparison delivered the PNG to synthetic Pi RPC
   and ACP peers. Exact load recovered a matching saved PNG. A rejected load sent zero extra prompts.
4. No open deliverables or expected failures. Provider accounts, model execution and live tools untested.
5. Ready for the independent whole-spec review. No questions.

### Wave 1 / attempt 2 — green

Starting HEAD `ee01cb7c46884316544bef923c9f0ade00b14c64`, observed base `79d4ec1b6d852d0dd3698b128ace715f76cdd464`.
Tasks T-01, T-02, T-03.

1. T-02 repaired artifacts.py and test_artifacts.py for the indexed PNG review finding.
   T-01 and T-03 unchanged.
2. Undo PNG filters and discard packed row padding before checking partial palettes. A callback
   allows the caller to check cancellation during larger indexed passes.
3. Four malformed inputs reproduced acceptance before the fix. Afterward 54 declared tests and
   393 affected tests passed. Lint, type checks, rules and sync clean. No E2E files changed.
4. Review findings 1–3 carry to T-08, T-06 and T-07 in Wave 2. No expected test failures.
5. Recheck Wave 2 against the repaired validator and wire its progress check.

### Wave 2 / attempt 2 — green

Starting HEAD `070e10f89702333c5df754410221ebdcd572a4c1`, observed base `79d4ec1b6d852d0dd3698b128ace715f76cdd464`.
Tasks T-04, T-05, T-06, T-07, T-08, T-09.

1. T-06 and T-07 repaired process.py and usecases.py with regression tests in test_process.py.
   T-08 repaired cli.py and test_cli.py. T-04, T-05 and T-09 stayed unchanged.
2. Reject conflicting repeated model values. Check UTF-8 before appending a chunk. Signal unsent
   internally when the atomic go write fails so the caller can clear a reservation with no submission.
   Check the wall deadline while reconstructing indexed samples. No sync output.
3. All three cases reproduced before repair. Both waves' exits passed after repair, including 193
   focused tests, lint, types, rules, sync, full affected tests (9042 passed, 4 skipped) and full E2E (454 passed, 12 skipped).
   Rebuilt isolated wheel passed pinned runtime, Pi RPC and exact ACP continuation checks again.
4. No remaining findings or expected failures. Live agent accounts and tools untested.
5. Close review with the regression evidence and proceed to Living Spec reconciliation.
