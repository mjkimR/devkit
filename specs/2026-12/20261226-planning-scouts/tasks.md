---
id: TASKS-planning-scouts
spec: SPEC-planning-scouts
plan: PLAN-planning-scouts
---

# Tasks for `SPEC-planning-scouts`

## Matched trial

- [x] **Task 1**: Audit the Host's paired fixtures, check missing evidence and record the adoption decision. Apply and test the blueprint only after a verified win.
  - **_Boundary**: `specs/2026-12/20261226-planning-scouts/`, `docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/scout.md`, `packages/devkit-development/tests/integration/bundles/spec/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: Replay the fixture and measurement checks in `PLAN-planning-scouts` §6 and run `just test-affected --base main`.
