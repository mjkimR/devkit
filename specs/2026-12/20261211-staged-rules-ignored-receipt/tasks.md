---
id: TASKS-staged-rules-ignored-receipt
spec: SPEC-staged-rules-ignored-receipt
plan: PLAN-staged-rules-ignored-receipt
---

# [TASKS-staged-rules-ignored-receipt] Staged rules gate keeps an ignored installation receipt

- [x] **Task 1**: Regression test reproducing the lost ignored receipt in a materialized snapshot
  - **_Boundary**: `packages/devkit/tests/integration/features/rules/engine/test_project.py`
  - _Requirements: AC-01_
  - **Verification**: `uv run pytest packages/devkit/tests/integration/features/rules/engine/test_project.py`
- [x] **Task 2**: Supply an ignored working-tree receipt to a materialized snapshot, with preservation tests
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/rules/repositories/workspace/snapshot.py`,
    `packages/devkit/src/devkit_agt/features/rules/usecases/project.py`,
    `packages/devkit/src/devkit_agt/features/rules/repositories/discovery.py`,
    `packages/devkit/tests/integration/features/rules/engine/test_project.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit/tests/integration/features/rules`
- [x] **Task 3**: Keep the capability statements on snapshot receipts in step
  - **_Boundary**: `docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md`,
    `docs/capabilities/gate/CAP-GATE-commit-gates.md`,
    `docs/capabilities/distribution/CAP-DIST-in-repo-bundles.md`,
    `specs/2026-12/20261211-staged-rules-ignored-receipt/reconcile.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run devkit rules check`
