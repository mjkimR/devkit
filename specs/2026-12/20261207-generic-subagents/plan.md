---
id: PLAN-generic-subagents
spec: SPEC-generic-subagents
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-generic-subagents` Generic development subagents in the docs bundle

## 1. Architecture Overview & Impact
- Target Area: distribution/
- Target Docs Blueprint: `PROP-generic-subagents-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `distribution/`
- `delivery/`
- `harness/`
- `docs/architecture/`
- `docs/decisions/`
- `docs/development/reference/`
- `.devkit/installation.json`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`
- `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/`
- `packages/devkit/src/devkit_agt/bundles/authoring/bundle/`
- `packages/devkit-catalog/`
- `packages/devkit-docs/tests/`
- `packages/devkit-spec/tests/`
- `packages/devkit-dist/tests/`
- `packages/devkit/src/devkit_agt/features/workflow/`
- `packages/devkit/tests/`
- `documents/`

### Excluded Boundaries:
- `packages/devkit-adaptive/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
