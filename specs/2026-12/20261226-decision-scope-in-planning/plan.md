---
id: PLAN-decision-scope-in-planning
spec: SPEC-decision-scope-in-planning
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-decision-scope-in-planning` Distinguish protected decisions from current design choices

## 1. Architecture Overview & Impact
- Target Area: <target area>
- Target Docs Blueprint: `PROP-decision-scope-in-planning-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`
- `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`
- `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`
- `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`
- `packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md`
- `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`
- `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`
- `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`
- `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`

### Excluded Boundaries:
- `packages/devkit-development/src/devkit_spec/features/`
- `docs/direction/invariants/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
