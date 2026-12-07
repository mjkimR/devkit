---
id: PLAN-living-spec-status-unification
spec: SPEC-living-spec-status-unification
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-living-spec-status-unification` Unify Living Spec frontmatter statuses and terminal handling

## 1. Architecture Overview & Impact
- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-living-spec-status-unification-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/capabilities/documents/CAP-DOCS-document-model.md`
- `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`
- `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
- `docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md`
- `docs/capabilities/governance/CAP-GOV-spec-rules.md`
- `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`
- `docs/capabilities/delivery/CAP-DLV-release-handbook.md`
- `docs/ux/viewer/UX-browse-formal-documents.md`
- `docs/usecases/documents/UC-find-the-right-documents.md`
- `docs/development/reference/rules.md`
- `docs/decisions/`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/src/devkit_docs/features/governance/`
- `packages/devkit-docs/src/devkit_docs/features/evidence/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/`
- `packages/devkit-docs/README.md`
- `packages/devkit-docs/tests/`
- `packages/devkit-spec/tests/`
- `packages/devkit-viewer/`
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/`
- `packages/devkit/tests/`
- `scripts/handbook.py`
- `tools/devkit-dev/`

### Excluded Boundaries:
- `specs/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
