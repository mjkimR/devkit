---
id: TASKS-sdd-task-entry
spec: SPEC-sdd-task-entry
plan: PLAN-sdd-task-entry
---

# Task Breakdown: `SPEC-sdd-task-entry` Run an explicit SDD task in an Adaptive project

## Wave 1

- [ ] [T-01] Resolve and inspect continuation policy
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/policy/`, `packages/devkit-spec/tests/integration/features/policy/`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/policy_
- [ ] [T-02] Verify retirement and transfer against deletion parents
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/governance/services/`, `packages/devkit-spec/tests/integration/features/governance/`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/governance_
- [ ] [T-03] Route and resume tasks in rendered Host and worker guidance
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, `packages/devkit-spec/tests/integration/bundles/spec/`, `packages/devkit-spec/tests/e2e/bundles/spec/`
  - _Requirements: AC-01, AC-03, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/bundles/spec_

## Wave 2

- [ ] [T-04] Forward evidence through all guarded operations and adapters
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/`, `packages/devkit-spec/src/devkit_spec/features/delivery/`, `packages/devkit-spec/tests/integration/features/proposals/`, `packages/devkit-spec/tests/integration/features/delivery/`
  - _Requirements: AC-02, AC-03_
  - _Depends-On: T-01_
  - _Exit-Check: just lint-check_
- [ ] [T-05] Exercise lifecycle parity, refusal and fresh process recovery
  - **_Boundary**: `packages/devkit-spec/tests/e2e/features/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - _Depends-On: T-01, T-02, T-03_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 452c6f7a5_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/e2e_
