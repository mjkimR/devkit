---
id: TASKS-orchestration-reply-style
spec: SPEC-orchestration-reply-style
plan: PLAN-orchestration-reply-style
---

# Task Breakdown: `SPEC-orchestration-reply-style` Move lightweight reply guidance into orchestration stance and retire response-style bundle

## Phase 1: Implementation
- [ ] **Task 1**: Exercise removal and deselect the repository bundle
  - **_Boundary**: `.devkit/config.toml`, `.devkit/installation.json`, `AGENTS.md`
  - _Requirements: AC-03_
  - **Verification**: Four disposable deployments, ownership tests and `uv run devkit sync --check`.
- [ ] **Task 2**: Carry direct reply guidance into both assets and verify parity
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/orchestration.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`
  - _Requirements: AC-01_
  - **Verification**: `uv run pytest bundles/devkit-essential/tests/integration` and reply examples.
- [ ] **Task 3**: Retire catalog resources and update inventory and consumer guidance
  - **_Boundary**: `bundles/devkit-catalog/src/devkit_catalog/response_style/`, `bundles/devkit-catalog/pyproject.toml`, `bundles/devkit-catalog/README.md`, `bundles/devkit-catalog/tests/integration/bundles/test_bundles.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_maintained_inventory.py`, `tests/e2e/smoke.sh`, `guides/INSTALL_GUIDE.md`, `guides/install/bundle-recommendations.md`, `.devkit/architecture.toml`
  - _Requirements: AC-02, AC-04_
  - **Verification**: Catalog and maintained inventory tests, `just smoke` and stale recommendation search.
