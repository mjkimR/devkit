---
id: TASKS-orchestrate-fast
spec: SPEC-orchestrate-fast
plan: PLAN-orchestrate-fast
---

# Task Breakdown: `SPEC-orchestrate-fast` Active delegation in orchestrate

## Phase 1: Implementation

- [x] **Task 1.1**: Add active dispatch, the unit-size rule, broader delegation on request and per-batch
  comparison to the skill, with failing contract tests first
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08_
  - **Verification**: `just test essential`

## Phase 2: Verification

- [x] **Task 2.1**: Verify active delegation without modes
  - **_Boundary**: `specs/2026-12/20261224-orchestrate-fast/`
  - _Requirements: AC-06, AC-08_
  - **Verification**: `just lint`, `just check`, `just test-affected` and `uv run devkit rules check --phase hygiene bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md`
