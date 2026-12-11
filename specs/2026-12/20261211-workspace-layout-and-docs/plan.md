---
id: PLAN-workspace-layout-and-docs
spec: SPEC-workspace-layout-and-docs
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-workspace-layout-and-docs` Reorganize 0.2.0 Monorepo Package Layout, Package READMEs, and Documentation Hubs

## 1. Architecture Overview & Impact
- Target Area: docs/architecture/
- Target Docs Blueprint: `PROP-workspace-layout-and-docs-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `packages/`
- `tools/`
- `examples/`
- `docs/architecture/`
- `docs/capabilities/`
- `docs/designs/`
- `docs/usecases/`
- `docs/domain/`
- `docs/operations/`
- `docs/development/`
- `docs/decisions/`
- `docs/_archive/`
- `guides/`
- `scripts/`
- `tests/`
- `.devkit/architecture.toml`
- `.devkit/generated.toml`
- `.devkit/config.toml`
- `.github/`
- `pyproject.toml`
- `uv.lock`
- `justfile`
- `VERSION`
- `README.md`
- `AGENTS.md`

### Excluded Boundaries:
- `models/devkit-embed/`
- `handbook/`
- `specs/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
