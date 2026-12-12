---
id: PLAN-orchestration-reply-style
spec: SPEC-orchestration-reply-style
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-orchestration-reply-style` Move lightweight reply guidance into orchestration stance and retire response-style bundle

## 1. Architecture Overview & Impact
- Target Area: capabilities/distribution/
- Target Docs Blueprint: `PROP-orchestration-reply-style-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `capabilities/distribution/CAP-DIST-content-packages.md`
- `capabilities/distribution/CAP-DIST-essential-bundle.md`
- `capabilities/distribution/CAP-DIST-sync-and-transactions.md`
- `docs/decisions/`
- `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md`
- `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md`
- `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`
- `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`
- `bundles/devkit-catalog/src/devkit_catalog/response_style/`
- `bundles/devkit-catalog/pyproject.toml`
- `bundles/devkit-catalog/README.md`
- `bundles/devkit-catalog/tests/integration/bundles/test_bundles.py`
- `packages/devkit-spec/tests/integration/bundles/spec/test_maintained_inventory.py`
- `tests/e2e/smoke.sh`
- `guides/INSTALL_GUIDE.md`
- `guides/install/bundle-recommendations.md`
- `docs/development/reference/distribution.md`
- `docs/development/reference/host.md`
- `.devkit/architecture.toml`
- `.devkit/config.toml`
- `.devkit/installation.json`
- `AGENTS.md`

### Excluded Boundaries:
- `packages/devkit-dist/src/`
- `packages/devkit-agt/src/`
- `extensions/devkit-dispatch/`
- `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
