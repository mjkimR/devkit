---
id: PLAN-handoff-conflict-resolution
spec: SPEC-handoff-conflict-resolution
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-handoff-conflict-resolution` Settle handoff reference-rewrite conflicts at integration without a manual base merge

## 1. Architecture Overview & Impact
- Target Area: capabilities/delivery/
- Target Docs Blueprint: `PROP-handoff-conflict-resolution-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md`
- `packages/devkit-spec/src/devkit_spec/features/proposals/`
- `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-integrate/references/recovery.md.jinja`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-next/references/post-handoff.md`
- `packages/devkit-spec/tests/`
- `packages/devkit-spec/README.md`

### Excluded Boundaries:
- `packages/devkit/`
- `docs/decisions/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
