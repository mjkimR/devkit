---
id: TASKS-code-sweep-coverage-protocol
spec: SPEC-code-sweep-coverage-protocol
plan: PLAN-code-sweep-coverage-protocol
---

# Task Breakdown for `SPEC-code-sweep-coverage-protocol`

## Phase 1. Skill and verification

- [ ] **Task 1**: Extract the protocol, update the router and verify its boundaries and coverage with integration tests.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/`, `bundles/devkit-essential/tests/integration/bundles/essential/test_code_sweep.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration`, `uv run devkit sync --check`
- [ ] **Task 2**: Record synthetic plans, returns, reconciliation and report results against Planning.
  - **_Boundary**: `specs/2026-12/20261212-code-sweep-coverage-protocol/plan.md`
  - _Requirements: AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: Compare all nine rows in `MAT-code-sweep-coverage-evidence` with the walkthrough.
