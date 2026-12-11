---
id: TASKS-dist-global-scope
spec: SPEC-dist-global-scope
plan: PLAN-dist-global-scope
---

# Task Breakdown: `SPEC-dist-global-scope` User-Global Asset Synchronization Scope in devkit-dist

## Phase 1: Implementation

- [x] **Task 1**: Installation layout threaded through the workspace path guard, transactions and receipt reader, with the workspace layout pinned to today's constants
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/models/layout.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/models/settings.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/workspace.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/transaction.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/receipt.py`, `packages/devkit-dist/tests/unit/features/distribution/`
  - _Requirements: AC-09, AC-15_
  - **Verification**: `uv run pytest packages/devkit-dist/tests -q`
- [x] **Task 2**: The `global_eligible` manifest key, with validation tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/services/bundles/manifest.py`, `packages/devkit-dist/tests/integration/features/distribution/test_bundle_validation.py`
  - _Requirements: AC-14_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_bundle_validation.py -q`
- [x] **Task 3**: Test isolation plugin for the global home, loaded by the root pytest configuration and both test scripts
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/repositories/home.py`, `packages/devkit-dist/tests/support/distsupport/global_home.py`, `packages/devkit-dist/tests/unit/features/distribution/test_global_home_plugin.py`, `packages/devkit-dist/pyproject.toml` (scope extension: AC-15 isolation also holds for a direct `pytest packages/devkit-dist/...` run, which reads this package configuration instead of the root one; deviation from D9 recorded in plan.md), `pyproject.toml`, `scripts/module.sh`, `scripts/dist_only.sh`
  - _Requirements: AC-15_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/unit/features/distribution/test_global_home_plugin.py -q`; `bash -n scripts/module.sh scripts/dist_only.sh`
- [x] **Task 4**: Global sync, recover, status, add and remove with eligibility, global configuration, destinations, contract citation, ownership, symlink refusal, downgrade notice and global advisory commands, with integration tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/inventory.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/global_scope.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/global_sync.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/status.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/commands.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/cli/selection.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/cli/output.py` (scope extension: AC-09 the global `--check` NOT_SYNCHRONIZED fix and the text sentinel name the global installation and `devkit sync --global`), `packages/devkit-dist/src/devkit_dist/features/distribution/models/errors.py`, `packages/devkit-dist/tests/integration/features/distribution/test_global_scope.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-10, AC-12, AC-13_
  - **Verification**: `uv run pytest packages/devkit-dist/tests -q`
- [x] **Task 5**: Global skill overlap notice in workspace sync and status, with integration tests
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/usecases/status.py`, `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/global_scope.py`, `packages/devkit-dist/tests/integration/features/distribution/test_global_overlap.py`
  - _Requirements: AC-11_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_global_overlap.py -q`
- [x] **Task 6**: Global section of the built-wheel smoke with a fixture content wheel
  - **_Boundary**: `tests/e2e/smoke.sh`, `tests/e2e/README.md`
  - _Requirements: AC-16_
  - **Verification**: `bash -n tests/e2e/smoke.sh`; `just smoke`
- [x] **Task 7**: Living Spec, references, guides and package README for global scope
  - **_Boundary**: `docs/capabilities/distribution/`, `docs/architecture/ARCH-05-4-distribution-components.md`, `docs/domain/distribution/DOMAIN-bundle-selection-and-installation.md`, `docs/operations/OPS-distribution-sync.md`, `docs/development/reference/distribution.md`, `docs/steering/glossary.md`, `guides/INSTALL_GUIDE.md`, `packages/devkit-dist/README.md`
  - _Requirements: AC-01, AC-11, AC-14_
  - **Verification**: `uv run devkit rules check`
