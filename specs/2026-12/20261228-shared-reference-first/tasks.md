---
id: TASKS-shared-reference-first
spec: SPEC-shared-reference-first
plan: PLAN-shared-reference-first
---

# Task breakdown for `SPEC-shared-reference-first`

## Phase 1. Shared guidance

- [ ] **Task 1.1** Share method selection and distinguish experiments from tests. Verify both routes and retain Adaptive iteration.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/reference-first.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/adaptive-dev.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/`, `packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py`, `packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/direction/intents/delivery/adaptive-evidence.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py` and the checks in plan §6.
