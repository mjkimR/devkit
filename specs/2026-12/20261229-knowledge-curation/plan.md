---
id: PLAN-knowledge-curation
spec: SPEC-knowledge-curation
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-knowledge-curation` Collect and apply external knowledge during development

## 1. Architecture Overview & Impact
- Target Area: behavior/capabilities/delivery/
- Target Docs Blueprint: `PROP-knowledge-curation-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/behavior/capabilities/delivery/`
- `docs/behavior/capabilities/harness/`
- `docs/behavior/capabilities/documents/`
- `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`
- `packages/devkit-development/tests/integration/bundles/`
- `packages/devkit-development/tests/support/spec_support/`
- `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`
- `packages/devkit-docs/tests/integration/bundles/docs/`

### Excluded Boundaries:
- `packages/devkit-dist/src/devkit_dist/features/search/`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `docs/direction/decisions/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
