---
id: TASKS-docs-sweep-follow-ups
spec: SPEC-docs-sweep-follow-ups
plan: PLAN-docs-sweep-follow-ups
---

# Task Breakdown: `SPEC-docs-sweep-follow-ups` Follow-ups from the docs compress sweep

## Phase 1: Implementation

- [x] [T-01] Retarget citations and replace copies with owner citations
  - **_Boundary**: `docs/domain/delivery/DOMAIN-feedback-lifecycle.md`, `docs/usecases/delivery/UC-route-development-intent.md`, `docs/usecases/delivery/UC-drive-development-to-integration.md`, `docs/usecases/distribution/UC-snapshot-bundle-sources.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/architecture/ARCH-08-2-resource-taxonomy.md`, `packages/devkit-docs/README.md`
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run --frozen devkit rules check`
- [x] [T-02] Name the owning assets in the rejection and rule-slug advisories
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py`, `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/backlog.py`, `packages/devkit-spec/tests/integration/features/proposals/test_backlog_guard.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py`
  - _Requirements: AC-03, AC-04_
  - **Verification**: `uv run --frozen pytest packages/devkit-spec/tests/integration/features/proposals -q`
- [x] [T-03] Link the primary checkout's viewer dependencies in a task worktree
  - **_Boundary**: `scripts/viewer.sh`, `.gitignore`, `packages/devkit/tests/integration/package/test_viewer_script.py`, `docs/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/development/reference/viewer.md`
  - _Requirements: AC-05, AC-06, AC-07, AC-08_
  - **Verification**: `uv run --frozen pytest packages/devkit/tests/integration/package/test_viewer_script.py -q` and `uv run --frozen devkit docs evidence --strict`
