---
id: TASKS-task-approach-policy
spec: SPEC-task-approach-policy
plan: PLAN-task-approach-policy
---

# Task Breakdown for `SPEC-task-approach-policy`

## Implementation

- [x] **Task 1** Implement read-only task resolution and its JSON adapter with paired library and subprocess tests.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/`, `packages/devkit-dist/src/devkit_dist/features/distribution/cli/configuration.py`, `packages/devkit-dist/tests/integration/features/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification** Run `just test-dist` and compare the before and after example.
