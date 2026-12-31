---
id: TASKS-skeleton-upkeep
spec: SPEC-skeleton-upkeep
plan: PLAN-skeleton-upkeep
---

# Task Breakdown: `SPEC-skeleton-upkeep` Restore missing documentation and compare installed seeds safely

## Phase 1: Implementation

- [x] **Task 1.1**: Remember installed seed digests on creation and preserve them across syncs.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/models/receipt.py`, `packages/devkit-dist/src/devkit_dist/features/project/repositories/receipt.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/models/results.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/`, `packages/devkit-dist/tests/`
  - _Requirements: AC-03_
  - **Verification**: Distribution receipt and sync tests.
- [x] **Task 1.2**: Provide the offline comparison and missing-only repair using installed assets.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/src/devkit_docs/adapters/`, `packages/devkit-docs/tests/integration/features/documents/`, `packages/devkit-docs/tests/unit/features/documents/`
  - _Requirements: AC-02, AC-03, AC-04_
  - **Verification**: Compare and repair temporary fixtures including a localized README.
- [x] **Task 1.3**: Warn about missing files and verify distribution and snapshot targeting.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/src/devkit_docs/features/governance/`, `packages/devkit-docs/tests/integration/bundles/docs/`, `.devkit/architecture.toml`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02_
  - **Verification**: Rule tests and workspace smoke.
- [x] **Task 1.4**: Explain ownership, recovery and merge choices.
  - **_Boundary**: `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`, `docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md`, `docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/reference/development/reference/docs.md`, `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: Run the installed commands and check references.
