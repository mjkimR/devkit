---
id: PLAN-external-evidence-source-scoping
spec: SPEC-external-evidence-source-scoping
---
<!-- devkit:skeleton -->

# Technical Plan: `SPEC-external-evidence-source-scoping` Add scope-aware graceful external evidence sources and Vitest tag CI

## 1. Architecture Overview & Impact
- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-external-evidence-source-scoping-target` (Living Spec targets for this plan and reconcile.md)

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`
- `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`
- `docs/decisions/`
- `docs/development/ci-cd.md`
- `docs/development/reference/viewer.md`
- `guides/INSTALL_GUIDE.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md`
- `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/src/devkit_docs/features/evidence/`
- `packages/devkit-docs/tests/`
- `packages/devkit-docs/README.md`
- `packages/devkit-viewer/`
- `packages/devkit/tests/integration/package/test_viewer_script.py`
- `scripts/viewer.sh`
- `.devkit/config.toml`
- `.devkit/installation.json`
- `.github/workflows/ci.yml`

### Excluded Boundaries:
- `specs/`

## 3. Verification & Test Plan
- <commands and checks that verify the acceptance criteria>
