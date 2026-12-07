---
id: PLAN-execution-size-xl-screening
spec: SPEC-execution-size-xl-screening
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-execution-size-xl-screening` Advisory execution-size estimates without size gates

## 1. Architecture Overview & Impact
- Target Area: capabilities/delivery/
- Target Docs Blueprint: `PROP-execution-size-xl-screening-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`
- `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
- `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`
- `docs/usecases/delivery/UC-route-development-intent.md`
- `packages/devkit-spec/src/devkit_spec/base/axes.py`
- `packages/devkit-spec/src/devkit_spec/features/proposals/`
- `packages/devkit-spec/src/devkit_spec/features/delivery/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-proposal.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/backlog.md.jinja`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/proposals-catalog.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/next-work.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/templates/proposal.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/decomposer.md`
- `packages/devkit-spec/tests/integration/features/proposals/`
- `packages/devkit-spec/tests/integration/features/delivery/`
- `packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py`
- `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`

### Excluded Boundaries:
- `packages/devkit-spec/src/devkit_spec/features/worker/`
- `packages/devkit/src/devkit_agt/features/workflow/`
- `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/subagents.py`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
