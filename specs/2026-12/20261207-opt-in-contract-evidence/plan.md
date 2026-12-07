---
id: PLAN-opt-in-contract-evidence
spec: SPEC-opt-in-contract-evidence
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-opt-in-contract-evidence` Make contract evidence opt-in and retire inline review rule markers

## 1. Architecture Overview & Impact
- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-opt-in-contract-evidence-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/architecture/ARCH-05-2-components.md`
- `docs/capabilities/`
- `docs/decisions/`
- `docs/steering/glossary.md`
- `guides/INSTALL_GUIDE.md`
- `packages/devkit-docs/README.md`
- `packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/src/devkit_docs/features/evidence/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/`
- `packages/devkit-docs/pyproject.toml`
- `packages/devkit-docs/tests/`
- `packages/devkit-dist/pyproject.toml`
- `packages/devkit-spec/src/devkit_spec/base/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/`
- `packages/devkit-spec/src/devkit_spec/features/governance/`
- `packages/devkit-spec/tests/`
- `packages/devkit-catalog/src/devkit_catalog/maintenance/`
- `packages/devkit-catalog/tests/`

### Excluded Boundaries:
- `specs/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
