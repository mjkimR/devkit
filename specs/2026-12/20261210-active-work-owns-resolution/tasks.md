---
id: TASKS-active-work-owns-resolution
spec: SPEC-active-work-owns-resolution
plan: PLAN-active-work-owns-resolution
---

# [TASKS-active-work-owns-resolution] Active work resolves boundaries.owns entries like RULE-proposal-boundaries

- [x] **Task 1**: Regression test reproducing the dropped docs-root-relative owns entries
  - **_Boundary**: `packages/devkit-spec/tests/integration/features/scope/test_active_work.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/scope/test_active_work.py`
- [x] **Task 2**: Resolve owns entries in RULE-proposal-boundaries order and reword the capability rule
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/scope/services/active_work.py`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/scope/`
