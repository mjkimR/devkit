---
id: TASKS-adaptive-single-trial
spec: SPEC-adaptive-single-trial
plan: PLAN-adaptive-single-trial
---

# Tasks for `SPEC-adaptive-single-trial`

- [x] **Task 1**: Separate single and competing comparisons in ordinary work and convergence, and test the review boundaries.
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_kernel.py`, `docs/decisions/2026-12/20261222-adaptive-single-trial.md`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/usecases/delivery/UC-advance-an-idea.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `just test adaptive` and review the selection scenarios against both paths.
