---
id: TASKS-sync-orphan-override-notice
spec: SPEC-sync-orphan-override-notice
plan: PLAN-sync-orphan-override-notice
---

# Task Breakdown: `SPEC-sync-orphan-override-notice` Sync notice for overrides of removed assets

## Phase 1: Implementation

- [x] **Task 1**: `OVERRIDE_ORPHANED` notice from every sync, with integration and CLI tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/`, `packages/devkit-dist/tests/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_override_orphaned.py packages/devkit-dist/tests/integration/features/distribution/test_subagent_move.py`
- [x] **Task 2**: Living Spec rule and reference row for the notice (the unit and source feedback paths hold the reconcile records and the disposition)
  - **_Boundary**: `docs/capabilities/distribution/`, `docs/development/reference/`, `specs/2026-12/20261207-sync-orphan-override-notice/`, `specs/2026-12/20261207-generic-subagents/feedback/sync-silent-on-override-of-removed-asset.md`
  - _Requirements: AC-01, AC-06_
  - **Verification**: `uv run devkit rules check --ci --base 6ca272282`
