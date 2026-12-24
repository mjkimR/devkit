---
id: TASKS-adaptive-shared-worktree
spec: SPEC-adaptive-shared-worktree
plan: PLAN-adaptive-shared-worktree
---

# Task Breakdown: `SPEC-adaptive-shared-worktree` Host discretion over adaptive orchestration

## Phase 1: Implementation

- [x] **Task 1**: Boundary attribution and overlap within one worktree
  - **_Boundary**: `packages/devkit-development/src/devkit_adaptive/`, `packages/devkit-development/tests/`
  - _Requirements: AC-03_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/features/boundary`
- [x] **Task 2**: Host discretion in guidance, decisions, rules, use cases and tests
  - **_Boundary**: `packages/devkit-development/`, `bundles/devkit-essential/`, `docs/`
  - _Requirements: AC-01, AC-02, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_adaptive_dev_kernel.py packages/devkit-development/tests/integration/bundles/test_adaptive_dev.py packages/devkit-development/tests/integration/bundles/test_adaptive_dev_documents.py`
