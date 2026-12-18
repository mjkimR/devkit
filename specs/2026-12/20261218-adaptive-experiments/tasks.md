---
id: TASKS-adaptive-experiments
spec: SPEC-adaptive-experiments
plan: PLAN-adaptive-experiments
---

# Task Breakdown for `SPEC-adaptive-experiments`

- [x] **Task 1** Guide method changes and verify the installed entry and reference.
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/evidence-and-iteration.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/bundles`
- [ ] **Task 2** Exercise the deployed guidance and record observations separately from inputs.
  - **_Boundary**: `specs/2026-12/20261218-adaptive-experiments/walkthrough.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - **Verification**: Replay E1–E6 including E3b with the installed reference and controlled fixture.
