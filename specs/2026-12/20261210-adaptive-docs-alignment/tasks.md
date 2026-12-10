---
id: TASKS-adaptive-docs-alignment
spec: SPEC-adaptive-docs-alignment
plan: PLAN-adaptive-docs-alignment
---

# Task Breakdown: `SPEC-adaptive-docs-alignment` Align adaptive-dev document guidance with the docs bundle

## Phase 1: Implementation
- [ ] **Task 1.1**: Point the adaptive-dev documents reference, documenter role and constitution at the docs bundle owners, with their tests
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/references/documents.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/roles/documenter.md`, `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/AGENTS.md`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py`, `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`, `packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`, `docs/capabilities/delivery/CAP-DLV-adaptive-development.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev_documents.py packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py packages/devkit-adaptive/tests/e2e/bundles/adaptive_dev`
- [ ] **Task 1.2**: Repair the area-rollup ADR's Confirmation reference
  - **_Boundary**: `docs/decisions/2026-12/20261209-area-rollup.md`
  - _Requirements: AC-08_
  - **Verification**: `uv run devkit rules check docs/decisions/2026-12/20261209-area-rollup.md`
