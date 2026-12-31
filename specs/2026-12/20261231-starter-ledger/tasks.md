---
id: TASKS-starter-ledger
spec: SPEC-starter-ledger
plan: PLAN-starter-ledger
---

# Task Breakdown: `SPEC-starter-ledger` Preserve starter origins across checkouts

## Phase 1: Implementation

- [x] **Task 1.1**: Persist and read shared documentation origins safely.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/`, `packages/devkit-dist/src/devkit_dist/features/project/`, `packages/devkit-dist/tests/`, `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/tests/`, `.devkit/architecture.toml`
  - _Requirements: AC-01, AC-02_
  - **Verification**: Sync and skeleton integration tests including a receipt-free checkout.
- [x] **Task 1.2**: Update ownership and migration guidance.
  - **_Boundary**: `guides/INSTALL_GUIDE.md`, `guides/MIGRATION.md`, `docs/reference/development/reference/docs.md`, `docs/system/designs/documents/DESIGN-starter-origins/design.md`, `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`, `docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md`, `docs/behavior/capabilities/distribution/CAP-DIST-workspace-ownership.md`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`
  - _Requirements: AC-01, AC-02_
  - **Verification**: Run document rules and verify the hash example.
