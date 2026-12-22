---
id: TASKS-adaptive-decision-tracking
spec: SPEC-adaptive-decision-tracking
plan: PLAN-adaptive-decision-tracking
---

# Task Breakdown: `SPEC-adaptive-decision-tracking` Trace Adaptive choices affected by a changed assumption

## Phase 1. Adaptive guidance

- [x] **Task 1**: Route immediate and resumed reviews to one procedure and verify its distribution and reports.
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/current-context.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/choice-impact.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`, `docs/materials/2026-12/20261222-adaptive-decision-tracking/`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`, `docs/usecases/delivery/UC-advance-an-idea.md`, `docs/development/reference/adaptive.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/bundles packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py` and compare the reports in `MAT-adaptive-choice-evidence` with each scenario.
