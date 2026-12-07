---
id: PLAN-active-work-cli-overlay
spec: SPEC-active-work-cli-overlay
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-active-work-cli-overlay` Compute active proposal and spec overlays in devkit docs lookup

## 1. Architecture Overview & Impact
- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-active-work-cli-overlay-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
- `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`
- `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`
- `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`
- `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`
- `docs/architecture/ARCH-05-2-components.md`
- `docs/decisions/`
- `.devkit/architecture.toml`
- `packages/devkit-docs/README.md`
- `packages/devkit-docs/src/devkit_docs/base/errors.py`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/src/devkit_docs/features/evidence/`
- `packages/devkit-docs/tests/`
- `packages/devkit-spec/pyproject.toml`
- `packages/devkit-spec/src/devkit_spec/features/proposals/`
- `packages/devkit-spec/src/devkit_spec/features/policy/`
- `packages/devkit-spec/src/devkit_spec/features/scope/`
- `packages/devkit-spec/src/devkit_spec/features/entrypoints/`
- `packages/devkit-spec/tests/`

### Excluded Boundaries:
- `specs/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
