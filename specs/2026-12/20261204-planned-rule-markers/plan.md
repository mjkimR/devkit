---
id: PLAN-planned-rule-markers
spec: SPEC-planned-rule-markers
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-planned-rule-markers` In-text planned and partial rule markers with relaxed living-spec guidance

## 1. Architecture Overview & Impact
- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-planned-rule-markers-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`
- `packages/devkit-spec/src/devkit_spec/features/proposals/`
- `packages/devkit-spec/src/devkit_spec/features/governance/`
- `packages/devkit-spec/src/devkit_spec/features/worker/`
- `packages/devkit-spec/src/devkit_spec/base/errors.py`
- `packages/devkit-spec/pyproject.toml`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/src/devkit_docs/features/governance/`
- `docs/capabilities/`
- `docs/usecases/governance/UC-keep-the-living-spec-consistent.md`
- `packages/devkit-docs/tests/`
- `packages/devkit-spec/tests/`

### Excluded Boundaries:
- `docs/decisions/`
- `specs/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
