---
id: TASKS-exec-pid-reuse
spec: SPEC-exec-pid-reuse
plan: PLAN-exec-pid-reuse
---

# [TASKS-exec-pid-reuse] Keep current ownership separate from history

- [x] **Task 1**: Reproduce PID reuse and exercise orphan and cancellation safeguards
  - **_Boundary**: `packages/devkit-agt/tests/integration/features/isolated_execution/test_pid_reuse.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: Run the regression file against the unfixed supervisor and confirm the characterized failures.
- [x] **Task 2**: Retire confirmed exits across both scans, retain history and verify current ownership
  - **_Boundary**: `packages/devkit-agt/src/devkit_agt/features/isolated_execution/repositories/runtime.py`, `packages/devkit-agt/tests/unit/features/isolated_execution/`, `packages/devkit-agt/tests/integration/features/isolated_execution/test_pid_reuse.py`, `docs/behavior/capabilities/harness/CAP-HARN-isolated-execution.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: Run the regression and preservation checks in `PLAN-exec-pid-reuse` §6.
