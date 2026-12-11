---
id: TASKS-merged-managed-block-digest
spec: SPEC-merged-managed-block-digest
plan: PLAN-merged-managed-block-digest
---

# [TASKS-merged-managed-block-digest] Accept a merged managed guidance block that matches a devkit rendering

- [ ] **Task 1**: Regression tests, then adoption of a merged block matching a devkit rendering in sync, remove and status
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/status.py`, `packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`, `docs/capabilities/distribution/CAP-DIST-workspace-ownership.md`, `specs/2026-12/feedback/20261211-merged-managed-block-misread-as-user-edit.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_guidance_block.py`
