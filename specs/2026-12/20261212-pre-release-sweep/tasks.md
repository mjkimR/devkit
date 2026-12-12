---
id: TASKS-pre-release-sweep
spec: SPEC-pre-release-sweep
plan: PLAN-pre-release-sweep
---

# Tasks for `SPEC-pre-release-sweep`

## Phase 1. Implementation

- [ ] **Task 1** Load spec commands on demand and test fresh-process imports.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/adapters/cli.py`, `packages/devkit-spec/src/devkit_spec/cli.py`, `packages/devkit-spec/tests/integration/features/policy/`
  - _Requirements: AC-01_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/policy` and differential timing.
- [ ] **Task 2** Consolidate rejection of proposal creation options.
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py`
  - _Requirements: AC-02_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_proposal_scaffold.py`
- [ ] **Task 3** Share adaptive revision and directory lookups.
  - **_Boundary**: `packages/devkit-adaptive/src/devkit_adaptive/utils/git.py`, `packages/devkit-adaptive/src/devkit_adaptive/features/boundary/repositories/`, `packages/devkit-adaptive/src/devkit_adaptive/features/plan/repositories/git.py`, `packages/devkit-adaptive/src/devkit_adaptive/features/plan/usecases/plan.py`
  - _Requirements: AC-03_
  - **Verification**: `uv run pytest packages/devkit-adaptive/tests/integration/features/boundary packages/devkit-adaptive/tests/integration/features/plan`
- [ ] **Task 4** Align the four passages and verify references.
  - **_Boundary**: `README.md`, `docs/development/reference/dispatch.md`, `docs/architecture/ARCH-05-1-containers.md`, `docs/usecases/delivery/UC-drive-development-to-integration.md`
  - _Requirements: AC-04_
  - **Verification**: `uv run devkit rules check README.md docs/development/reference/dispatch.md docs/architecture docs/usecases`
