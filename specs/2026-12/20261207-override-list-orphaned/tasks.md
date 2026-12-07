---
id: TASKS-override-list-orphaned
spec: SPEC-override-list-orphaned
plan: PLAN-override-list-orphaned
---

# Task Breakdown: `SPEC-override-list-orphaned` Mark orphaned overrides in override list

## Phase 1: Implementation

- [x] **Task 1.1**: `orphaned` field on `override list` entries, with CLI tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/`, `packages/devkit-dist/tests/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_override_orphaned.py`

- [x] **Task 1.2**: Living Spec: capability, domain and reference name the marker and the warning (source feedback disposition is recorded in reconcile.md)
  - **_Boundary**: `docs/capabilities/distribution/`, `docs/domain/distribution/`, `docs/development/reference/`, `specs/2026-12/20261207-sync-orphan-override-notice/feedback/override-list-does-not-mark-orphaned-overrides.md`, `specs/2026-12/20261207-sync-orphan-override-notice/feedback/override-lifecycle-domain-omits-orphaned-warning.md`
  - _Requirements: AC-04_
  - **Verification**: `uv run devkit rules check --ci --base d1aee369c`
