---
id: TASKS-adaptive-reference-priority
spec: SPEC-adaptive-reference-priority
plan: PLAN-adaptive-reference-priority
---

# Task Breakdown for `SPEC-adaptive-reference-priority`

## Phase 1. Adaptive evidence choices

- [x] **Task 1** Record the owner’s priority, adopt it for Adaptive decisions and illustrate the exceptions.
  - **_Boundary**: `docs/direction/intents/delivery/adaptive-evidence.md`, `docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/behavior/usecases/delivery/UC-advance-an-idea.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run devkit docs choices --owner CAP-DLV-adaptive-development --mode adaptive`
- [x] **Task 2** Apply the priority across Adaptive guidance and verify the delivered assets and exceptions.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/adaptive-dev.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/adaptive/roles/`, `packages/devkit-development/tests/integration/bundles/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/` and the scenario checks in `PLAN-adaptive-reference-priority` §6.
