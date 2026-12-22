---
id: TASKS-adaptive-steering
spec: SPEC-adaptive-steering
plan: PLAN-adaptive-steering
---

# Tasks for `SPEC-adaptive-steering`

- [ ] **Task 1**: Project steering, constrain the Host loops and verify selection and recovery.
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/`, `packages/devkit-adaptive/tests/`, `docs/decisions/2026-12/20261222-adaptive-steering.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09_
  - **Verification**: `just test adaptive` and scenario review.
- [ ] **Task 2**: Document the controls and verify the example against deployed syntax.
  - **_Boundary**: `packages/devkit-adaptive/README.md`, `guides/INSTALL_GUIDE.md`, `docs/architecture/ARCH-07-deployment.md`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/usecases/delivery/UC-advance-an-idea.md`
  - _Requirements: AC-01, AC-03, AC-06, AC-07_
  - **Verification**: `uv run devkit rules check` on the changed documents.
