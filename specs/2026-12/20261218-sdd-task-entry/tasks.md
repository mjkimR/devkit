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

- [x] [T-04] Forward evidence through all guarded operations and adapters
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/`, `packages/devkit-spec/src/devkit_spec/features/delivery/`, `packages/devkit-spec/tests/integration/features/proposals/`, `packages/devkit-spec/tests/integration/features/delivery/`
  - _Requirements: AC-02, AC-03_
  - _Depends-On: T-01_
  - _Exit-Check: just lint-check_
- [x] [T-05] Exercise lifecycle parity, refusal and fresh process recovery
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

### Wave 2 / attempt 1 — green

Starting HEAD and observed base `2d55b72ff816a35565d57f6e96b301b23e4691c5`. T-04, T-05.

1. T-04 delivery cli proposals, specs, task_context, delivery usecases handoff, native_handoff, native_plan_accept,
   specs, proposal usecases accept, binding, handoff, scaffold, specs and delivery tests test_composed_output,
   test_handoff_commit, test_task_guards. T-05 test_task_lifecycle.py.
2. Omitted input keeps the legacy handoff call shape after combined tests exposed strict call signatures.
   The advisory check now proves a recovery action exists before inspecting it. The Host and reviewer decisions
   in the consumer fixture are simulated. The installed interpreter executes the shell-parsed handoff arguments.
   HEAD, index and path union verified. Emulated isolation cannot attribute sibling writes.
3. All exits passed. Focused integration (877), devkit-spec E2E (93), just lint-check, just check,
   just test-affected --base 452c6f7a5 (2158), sync --check, rules and diff checks.
   On the same Adaptive checkout, omitted spec new returned 2 with no Unit or index/ref change.
   With the original /spec evidence it returned 0 at specify. The next ordinary task remained Adaptive.
4. No outstanding issues or expected failures.
5. Ready for independent whole-range review.

### Wave 1 / attempt 2 — green

Starting HEAD and observed base `293e8e2aba393d142a241f4ca1b9c3426d4ba2dd`. T-01, T-02, T-03.

1. T-02 ownership.py, retirement.py and test_ownership.py only. T-01 and T-03 unchanged.
2. Approval schema checked against pinned blobs because the workflow parser is private.
   Free-form material prose stays exempt under the existing document rules.
3. Eight regression failures reproduced before repair. All 13 controls passed afterward.
   Focused integration (890), affected unit and integration (2139 from 293e8e2ab), lint, types, sync,
   rules, diff and spec E2E (93) passed. No E2E file changes.
4. No outstanding expected failures. Reverify review-01 after Wave 2.
5. Repeat final checks on the combined tree.

### Wave 2 / attempt 2 — green

Starting HEAD and observed base `0b1e07f78b31804759dc5d31498d373aeecd129c`. T-04, T-05.

1. T-04 and T-05 unchanged. Replayed both tasks on the repaired T-02 input.
2. The lint and type checks covered the identical combined Python source in the preceding attempt.
3. Passed all 890 focused integration tests, 93 E2E tests, just test-affected --base 452c6f7a5 (2171),
   just lint-check, just check, sync --check, CI rules and diff checks.
4. No outstanding failures. Review-01 fixes are ready for re-verification.
5. Recheck the fixes and their effects in a fresh whole-batch review.
