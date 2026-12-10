---
id: PLAN-adaptive-orchestration-kernel
spec: SPEC-adaptive-orchestration-kernel
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-adaptive-orchestration-kernel` Recast adaptive-dev as a thin orchestration kernel

## 1. Architecture Overview & Impact
- Target Area: delivery/
- Target Docs Blueprint: `PROP-adaptive-orchestration-kernel-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `delivery/`
- `packages/devkit-adaptive/`
- `docs/usecases/delivery/`
- `docs/architecture/`
- `docs/operations/`
- `docs/designs/delivery/`
- `docs/decisions/`
- `docs/development/reference/adaptive.md`
- `docs/steering/glossary.md`
- `docs/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md`
- `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/tests/`
- `.devkit/architecture.toml`
- `tests/e2e/smoke.sh`
- `scripts/`
- `pyproject.toml`
- `uv.lock`
- `tools/devkit-dev/tests/integration/`
- `guides/`
- `README.md`
- `packages/devkit-adaptive/README.md`

### Excluded Boundaries:
- `packages/devkit-spec/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
