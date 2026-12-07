---
id: PLAN-decouple-planned-rule-markers
spec: SPEC-decouple-planned-rule-markers
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-decouple-planned-rule-markers` Decouple planned rule markers from work IDs and simplify proposal conflict handling

## 1. Architecture Overview & Impact
- Target Area: capabilities/delivery/
- Target Docs Blueprint: `PROP-decouple-planned-rule-markers-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/capabilities/documents/CAP-DOCS-document-model.md`
- `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`
- `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
- `docs/capabilities/governance/CAP-GOV-spec-rules.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
- `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`
- `docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md`
- `docs/decisions/`
- `docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md`
- `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`
- `docs/steering/glossary.md`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/src/devkit_docs/features/evidence/`
- `packages/devkit-docs/src/devkit_docs/features/governance/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/`
- `packages/devkit-docs/tests/`
- `packages/devkit-spec/src/devkit_spec/base/`
- `packages/devkit-spec/src/devkit_spec/features/proposals/`
- `packages/devkit-spec/src/devkit_spec/features/governance/`
- `packages/devkit-spec/src/devkit_spec/features/worker/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/`
- `packages/devkit-spec/tests/`
- `packages/devkit-catalog/src/devkit_catalog/maintenance/`
- `packages/devkit-catalog/tests/`

### Excluded Boundaries:
- `specs/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
