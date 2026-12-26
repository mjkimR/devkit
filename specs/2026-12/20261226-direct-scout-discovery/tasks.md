---
id: TASKS-direct-scout-discovery
spec: SPEC-direct-scout-discovery
plan: PLAN-direct-scout-discovery
---

# Task Breakdown for `SPEC-direct-scout-discovery`

## Implementation

- [ ] **Task 1**: Record the decision, route direct Scout lookup and test the shared contract and commands
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/scout.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/planning-worker.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/development-worker.md`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`, `packages/devkit-development/tests/integration/bundles/spec/test_orchestration_base.py`, `docs/decisions/records/2026-12/20261226-direct-scout-discovery.md`, `docs/decisions/records/2026-12/20261226-decision-context.md`, `docs/decisions/records/2026-12/20261226-sdd-delegation-depth.md`, `docs/direction/intents/delivery/direct-scout-discovery.md`, `docs/direction/intents/delivery/sdd-delegation-depth.md`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-specify/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-sync/SKILL.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/intent-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py`, `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`, `docs/decisions/records/2026-12/20261226-decision-discovery.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles` and `PLAN-direct-scout-discovery` §6.
