---
id: PLAN-essential-package
spec: SPEC-essential-package
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-essential-package` Extract devkit-essential Subagents and Core Explicit Workflow Skills

## 1. Architecture Overview & Impact
- Target Area: capabilities/distribution/
- Target Docs Blueprint: `PROP-essential-package-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/architecture/`
- `docs/capabilities/distribution/`
- `docs/capabilities/documents/`
- `docs/capabilities/delivery/`
- `docs/capabilities/harness/`
- `docs/capabilities/traceability/`
- `docs/usecases/`
- `docs/designs/delivery/`
- `docs/development/reference/`
- `guides/`
- `packages/`
- `packages/devkit-docs/`
- `packages/devkit-catalog/`
- `packages/devkit-spec/`
- `packages/devkit-adaptive/`
- `packages/devkit/`
- `scripts/`
- `tests/e2e/`
- `tools/devkit-dev/tests/`
- `.devkit/architecture.toml`
- `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py`
- `pyproject.toml`
- `README.md`

### Excluded Boundaries:
- `packages/devkit-dist/src/`
- `packages/devkit-viewer/`
- `models/devkit-embed/`
- `docs/decisions/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
