---
id: TASKS-external-evidence-source-scoping
spec: SPEC-external-evidence-source-scoping
plan: PLAN-external-evidence-source-scoping
---

# Task Breakdown: `SPEC-external-evidence-source-scoping` Add scope-aware graceful external evidence sources and Vitest tag CI

## Phase 1: Evidence collection

- [x] **Task 1.1**: Source `capabilities`, scoped routing, scope enforcement and warning source keys in the collection, report and lookup, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/unit/features/evidence/`, `packages/devkit-docs/tests/e2e/features/evidence/`, `packages/devkit-docs/tests/support/docs_support/sources.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/unit/features/evidence`
- [x] **Task 1.2**: Unavailable source, uncollected statuses and summary, lookup with an unavailable source and the narrowed broken-source failure, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/e2e/features/evidence/`, `docs/steering/glossary.md` (scope extension: the Rule status entry restates CAP-DOCS-contract-evidence 3.7 rule 9, the uncollected no-status state)
  - _Requirements: AC-05, AC-06, AC-07, AC-08_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/e2e/features/evidence`

## Phase 2: Repository wiring

- [x] **Task 2.1**: `scripts/viewer.sh contract-index` exits `69` without `node` or `node_modules`, with script tests
  - **_Boundary**: `scripts/viewer.sh`, `packages/devkit/tests/integration/package/test_viewer_script.py`
  - _Requirements: AC-09_
  - **Verification**: `uv run pytest packages/devkit/tests/integration/package/test_viewer_script.py`
- [x] **Task 2.2**: Scoped `viewer` source, `just init` worktree setup and the strict evidence step of the CI `viewer` job
  - **_Boundary**: `.devkit/config.toml`, `.github/workflows/ci.yml`
  - _Requirements: AC-10_
  - **Verification**: `uv run devkit docs evidence --strict --limit 1`; `uv run devkit docs evidence --area documents --limit 1`

## Phase 3: Template and guides

- [x] **Task 3.1**: `capabilities` in the config template and the evidence-source passages of the README, install guide, CI/CD and viewer reference, with the template test
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/config.py`, `packages/devkit-docs/tests/integration/features/documents/test_config_template.py`, `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`, `docs/development/ci-cd.md`, `docs/development/reference/viewer.md`
  - _Requirements: AC-11_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/documents/test_config_template.py`; `git diff --check`
