---
id: TASKS-sdd-task-entry
spec: SPEC-sdd-task-entry
plan: PLAN-sdd-task-entry
---

# Task Breakdown: `SPEC-sdd-task-entry` Run an explicit SDD task in an Adaptive project

## Wave 1

- [x] [T-01] Resolve and inspect continuation policy
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/policy/`, `packages/devkit-spec/tests/integration/features/policy/`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/policy_
- [x] [T-02] Verify retirement and transfer against deletion parents
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/governance/services/`, `packages/devkit-spec/tests/integration/features/governance/`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-spec/tests/integration/features/governance_
- [x] [T-03] Route and resume tasks in rendered Host and worker guidance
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

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD and observed base `1137c9642c4b1bfb1574226c93895504c608802d`. T-01, T-02, T-03.

1. T-01 policy exports, CLI, lifecycle, inspect and test_task_context.py. T-02 applicability.py, ownership.py,
   retirement.py and test_ownership.py. T-03 constitution, spec-pointer, spec, spec-next, spec-delegate,
   spec-orchestrate, spec-review-proposal and worker/operator guidance test_task_intake.py and test_retirement_gate.py.
   `AGENTS.md` (sync output), `.devkit/installation.json` (sync output).
2. Guard implementation lives with the policy use case to keep service dependencies directed.
   A combined check rejected a CLI-to-service import. The CLI now rejects repeated options locally.
   The installed bundle hook test belongs in T-03 E2E under project testing policy.
   Compared the declared union, HEAD, index and untracked paths. Emulated isolation cannot attribute sibling edits.
3. Passed policy (108), governance (63), bundle (706), real hook E2E (2), just lint-check, just check, sync --check, rules and
   just test-affected --base 1137c9642 --tier unit-integration (2133).
4. No outstanding findings or expected failures.
5. T-04 and T-05 can use require_sdd with task_context and CLI-local duplicate option checks.
