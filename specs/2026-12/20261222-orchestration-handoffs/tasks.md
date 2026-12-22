---
id: TASKS-orchestration-handoffs
spec: SPEC-orchestration-handoffs
plan: PLAN-orchestration-handoffs
---

# Task Breakdown: `SPEC-orchestration-handoffs`

## Wave 1

- [x] [T-01] Resolve routing precedence, context isolation and caller comparisons
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate`, `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py_
- [x] [T-02] Bound research roles, experiments, workspace allocation and retention
  - **_Boundary**: `bundles/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/deep-research`, `bundles/devkit-catalog/tests/integration/bundles/test_deep_research.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q bundles/devkit-catalog/tests/integration/bundles/test_deep_research.py_
- [x] [T-03] Carry discovery evidence rules, candidate inputs and comparison boundaries
  - **_Boundary**: `bundles/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery`, `bundles/devkit-catalog/tests/integration/bundles/test_discovery_handoffs.py`
  - _Requirements: AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q bundles/devkit-catalog/tests/integration/bundles/test_discovery_handoffs.py_
- [x] [T-04] Clarify design critique inputs, responses and completion
  - **_Boundary**: `bundles/devkit-catalog/src/devkit_catalog/design_explore/bundle/skills/design-explore`, `bundles/devkit-catalog/tests/integration/bundles/test_design_explore.py`
  - _Requirements: AC-04_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q bundles/devkit-catalog/tests/integration/bundles/test_design_explore.py_
- [x] [T-05] Separate setup, read-only audit and authorized Impeccable writes
  - **_Boundary**: `bundles/devkit-catalog/src/devkit_catalog/app_uiux_improve/bundle/skills/app-uiux-improve`, `bundles/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py`
  - _Requirements: AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q bundles/devkit-catalog/tests/integration/bundles/test_app_uiux_improve.py_
- [x] [T-06] Reject incomplete reviews, separate batch recovery and align session reporting
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec`, `packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py`
  - _Requirements: AC-06_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen pytest -q packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base 6b42633aa92f751de986f3c9879f87f3fd1f83bc_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD: c2d50773253722887afe444a3d879c0c7a42f32b
Observed base: 6b42633aa92f751de986f3c9879f87f3fd1f83bc
Tasks: T-01, T-02, T-03, T-04, T-05, T-06

1. Changes matched the declared files. T-01 updated the stance and skill together. T-02 covered the research
   entry, workspace, orchestration, synthesis and critic. T-03 and T-04 updated their entries and delegation.
   T-05 covered the entry, orchestration, context links and session. T-06 updated the router and lens procedure.
   Each task includes its named tests. Host sync updated `.devkit/installation.json` (sync output).
2. No plan deviations. The host compared the combined paths with the clean baseline. Emulated boundaries
   cannot independently attribute edits within the authorized union to individual writers.
3. All six focused test files passed together. Lint, type, affected tests, hygiene, sync and rule checks passed.
   Read-only scenarios exercised research resume, blocked review and an audit requiring writes.
4. No deferred deliverables or expected failures. No live external Impeccable session was requested or run.
5. Final wave. Ready for independent review.
