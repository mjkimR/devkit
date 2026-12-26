---
id: TASKS-devkit-project-steering
spec: SPEC-devkit-project-steering
plan: PLAN-devkit-project-steering
---

# Tasks for `SPEC-devkit-project-steering`

## Phase 1

- [ ] **Task 1** Publish and read back the five goals as a collection.
  - **_Boundary**: `docs/direction/steering/agent-first.md`, `docs/direction/steering/human-agency.md`, `docs/direction/steering/proportional-guardrails.md`, `docs/direction/steering/context-efficiency.md`, `docs/direction/steering/maintainability.md`
  - _Requirements: AC-01, AC-02_
  - **Verification** Run `uv run devkit rules check docs/direction/steering` and check the five decisions and limits in `PLAN-devkit-project-steering` §6.
