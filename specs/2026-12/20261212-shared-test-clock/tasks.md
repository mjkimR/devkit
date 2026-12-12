---
id: TASKS-shared-test-clock
spec: SPEC-shared-test-clock
plan: PLAN-shared-test-clock
---

# Task Breakdown for `SPEC-shared-test-clock`

## Implementation

- [ ] **Task 1** Add the shared clock, its structure declaration and isolation and validation tests.
  - **_Boundary**: `tools/devkit-dev/src/devkit_dev/testing.py`, `tools/devkit-dev/tests/unit/test_testing.py`, `.devkit/architecture.toml`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run pytest tools/devkit-dev/tests/unit/test_testing.py`
- [ ] **Task 2** Exercise the core reading method and both error paths from a package-local unit test.
  - **_Boundary**: `libs/devkit-core/src/devkit_core/core/deadline.py`, `libs/devkit-core/tests/unit/core/test_deadline.py`, `libs/devkit-core/tests/integration/core/test_deadline.py`, `libs/devkit-core/pyproject.toml`
  - _Requirements: AC-03, AC-06_
  - **Verification**: `uv run pytest libs/devkit-core/tests/unit/core/test_deadline.py libs/devkit-core/tests/integration/core/test_deadline.py`
- [ ] **Task 3** Advance only collector budgets, preserve source deadlines and verify both consumers and selection.
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/scope/test_collection.py`, `packages/devkit-spec/pyproject.toml`
  - _Requirements: AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/scope/test_collection.py` and the selection and import checks in `PLAN-shared-test-clock`.
