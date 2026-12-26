---
id: TASKS-decision-handoff
spec: SPEC-decision-handoff
plan: PLAN-decision-handoff
---

# Task Breakdown: `SPEC-decision-handoff` Carry required decision sources into development

## Phase 1: Implementation
- [x] **Task 1**: Carry the scenario through Planning, specification, plan and tasks with guidance tests.
  - **_Boundary**: `docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-tasks/SKILL.md`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`
  - _Requirements: AC-02, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`
- [x] **Task 2**: Apply the readings in direct and delegated edits, handle gaps and test the shipped guidance.
  - **_Boundary**: `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py` and §6 replay.
