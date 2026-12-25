---
id: PLAN-shared-code-catalog
spec: SPEC-shared-code-catalog
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-shared-code-catalog` Find and reuse shared code through source markers and a topic map

## 1. Architecture Overview & Impact
- Target Area: harness/
- Target Docs Blueprint: `PROP-shared-code-catalog-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `harness/`
- `delivery/`
- `distribution/`
- `libs/devkit-core/src/`
- `libs/devkit-cli/src/`
- `libs/devkit-advisory/src/`
- `packages/devkit-agt/`
- `packages/devkit-dist/src/`
- `packages/devkit-docs/src/`
- `packages/devkit-development/src/`
- `bundles/devkit-catalog/src/devkit_catalog/cli_tool/`
- `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/code-sweep/`
- `docs/architecture/`
- `docs/development/reference/`
- `docs/steering/glossary.md`
- `guides/install/bundle-recommendations.md`
- `.devkit/config.toml`
- `.devkit/architecture.toml`

### Excluded Boundaries:
- `docs/decisions/`
- `extensions/devkit-dispatch/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
