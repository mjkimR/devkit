---
id: PLAN-spec-wave-execution
spec: SPEC-spec-wave-execution
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-spec-wave-execution` Intra-spec wave execution within one spec worktree

## 1. Architecture Overview & Impact
- Target Area: capabilities/delivery/
- Target Docs Blueprint: `PROP-spec-wave-execution-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`
- `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`
- `docs/capabilities/harness/CAP-HARN-command-mount.md`
- `docs/usecases/delivery/UC-drive-development-to-integration.md`
- `docs/architecture/ARCH-04-delivery-strategy.md`
- `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`
- `docs/architecture/ARCH-04-2-delivery-policy.md`
- `docs/architecture/ARCH-05-2-components.md`
- `docs/domain/delivery/DOMAIN-delivery-relationships.md`
- `docs/designs/delivery/`
- `docs/operations/`
- `packages/devkit-spec/README.md`
- `packages/devkit-spec/src/devkit_spec/cli.py`
- `packages/devkit-spec/src/devkit_spec/base/errors.py`
- `packages/devkit-spec/src/devkit_spec/features/entrypoints/`
- `packages/devkit-spec/src/devkit_spec/features/worker/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/bundle.toml`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-tasks/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/effort.md.jinja`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/`
- `packages/devkit-spec/tests/unit/features/entrypoints/`
- `packages/devkit-spec/tests/unit/features/worker/`
- `packages/devkit-spec/tests/integration/features/entrypoints/`
- `packages/devkit-spec/tests/integration/features/worker/`
- `packages/devkit-spec/tests/integration/bundles/spec/`

### Excluded Boundaries:
- `packages/devkit-adaptive/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
