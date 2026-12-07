---
id: TASKS-active-work-cli-overlay
spec: SPEC-active-work-cli-overlay
plan: PLAN-active-work-cli-overlay
---

# Task Breakdown: `SPEC-active-work-cli-overlay` Compute active proposal and spec overlays in devkit docs lookup

## Phase 1: devkit-docs contract and commands

- [x] **Task 1.1**: The `devkit.docs.active_work` contract: provider calls, validation, exact path matching, ordering, failure isolation and skipped-source notice, with unit tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/base/errors.py`, `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/unit/features/documents/`, `packages/devkit-docs/tests/support/docs_support/active_work.py`
  - _Requirements: AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents/test_active_work.py`
- [x] **Task 1.2**: `devkit docs show` on document IDs with active work, collection only for rules, widened summary and JSON, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/e2e/features/evidence/`
  - _Requirements: AC-01, AC-02, AC-03, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/evidence`
- [x] **Task 1.3**: `devkit docs list --active-work` and unchanged default browse commands, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/integration/features/documents/`
  - _Requirements: AC-06_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/documents`

## Phase 2: devkit-spec provider

- [x] **Task 2.1**: The devkit-spec provider over the checkout and local activity branches, its entry point and tests
  - **_Boundary**: `packages/devkit-spec/pyproject.toml`, `packages/devkit-spec/src/devkit_spec/features/scope/`, `packages/devkit-spec/tests/integration/features/scope/`
  - _Requirements: AC-07, AC-08, AC-09, AC-10_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/scope/test_active_work.py`

## Phase 3: Living Spec documents

- [x] **Task 3.1**: Land the planned rules and the blueprint's non-rule edits in the capabilities, architecture and package README
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`, `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`, `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`, `docs/architecture/ARCH-05-2-components.md`, `docs/decisions/`, `packages/devkit-docs/README.md`
  - _Requirements: AC-11_
  - **Verification**: `uv run devkit rules check`
