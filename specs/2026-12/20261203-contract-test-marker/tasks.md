---
id: TASKS-contract-test-marker
spec: SPEC-contract-test-marker
plan: PLAN-contract-test-marker
---

# Task Breakdown: `SPEC-contract-test-marker` contract pytest marker with collection-time validation and coverage report

## Phase 1: Plugin

- [x] **Task 1.1**: Evidence models, mark-form services and the validation use case, with unit tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/unit/features/evidence/`
  - _Requirements: AC-03, AC-04, AC-08_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/evidence`
- [x] **Task 1.2**: The `devkit-contract` pytest plugin and its `pytest11` entry point, with in-process pytester tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py`, `packages/devkit-docs/pyproject.toml`, `packages/devkit-docs/tests/integration/adapters/`, `packages/devkit-docs/tests/support/docs_support/contract.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-07, AC-08_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/adapters`
- [x] **Task 1.3**: `--strict-markers` in every pytest configuration, the `contract` marker line in `devkit-dist`, the configuration test and the xdist and dist-ini E2E runs
  - **_Boundary**: `pyproject.toml`, `packages/devkit-advisory/pyproject.toml`, `packages/devkit-cli/pyproject.toml`, `packages/devkit-core/pyproject.toml`, `packages/devkit-dist/pyproject.toml`, `packages/devkit-docs/pyproject.toml`, `packages/devkit-mcp/pyproject.toml`, `packages/devkit-spec/pyproject.toml`, `packages/devkit-viewer/pyproject.toml`, `packages/devkit/pyproject.toml`, `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py`, `packages/devkit-docs/tests/e2e/features/evidence/`
  - _Requirements: AC-06, AC-07, AC-09_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/package/test_pytest_configuration.py packages/devkit-docs/tests/e2e/features/evidence && uv run pytest --collect-only -q`

## Phase 2: Report

- [x] **Task 2.1**: Collection repository, collection and report use cases and `devkit docs evidence`, with integration and E2E tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/e2e/features/evidence/`
  - _Requirements: AC-10, AC-11, AC-12, AC-13_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/e2e/features/evidence`

## Phase 3: Contract documents

- [x] **Task 3.1**: Feature declaration, CAP-DOCS-contract-evidence, lookup scope, architecture, glossary, reference README, package README and the consumer upgrade bullet
  - **_Boundary**: `.devkit/architecture.toml`, `docs/capabilities/documents/`, `docs/architecture/ARCH-05-2-components.md`, `docs/steering/glossary.md`, `docs/development/reference/README.md`, `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`
  - _Requirements: AC-14_
  - **Verification**: `uv run devkit rules check --ci --base a3a372836`
