---
id: PLAN-host-only-delivery-model
spec: SPEC-host-only-delivery-model
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-host-only-delivery-model` Retire the Host-less pipeline topology

## 1. Architecture Overview & Impact
- Target Area: delivery/
- Target Docs Blueprint: `PROP-host-only-delivery-model-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `delivery/`
- `distribution/`
- `architecture/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`
- `packages/devkit-spec/src/devkit_spec/features/`
- `packages/devkit-dist/src/devkit_dist/features/`
- `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/`
- `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/`
- `development/`
- `guides/`
- `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
- `docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md`
- `docs/usecases/governance/UC-speed-up-selected-slow-operations.md`
- `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`
- `docs/steering/glossary.md`
- `packages/devkit-catalog/README.md`
- `docs/decisions/2026-11/20261102-orchestration-workers.md`
- `docs/decisions/2026-10/20261022-proposal-acceptance.md`
- `docs/decisions/2026-10/20261022-configuration-language-and-rendering.md`
- `docs/decisions/2026-11/20261102-delivery-classification.md`
- `docs/decisions/2026-11/20261110-verification-execution-ownership.md`
- `docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md`
- `docs/decisions/2026-11/20261102-retire-native-approval-and-moved-ownership-clauses.md`
- `docs/decisions/2026-11/20261102-local-and-pull-request-integration.md`
- `docs/decisions/2026-11/20261102-test-selection-and-ci.md`
- `docs/decisions/2026-12/20261207-spec-worktree-orchestrator.md`
- `docs/decisions/2026-11/20261102-delivery-approval-and-lifecycle-authority.md`
- `docs/capabilities/worktree/CAP-WT-task-worktrees.md`
- `docs/capabilities/integration/CAP-INT-mcp-services.md`
- `docs/usecases/delivery/UC-drive-development-to-integration.md`
- `packages/devkit-spec/src/devkit_spec/base/errors.py`
- `packages/devkit-spec/README.md`
- `packages/devkit-spec/tests/`
- `packages/devkit-dist/tests/`

### Excluded Boundaries:
- `specs/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
