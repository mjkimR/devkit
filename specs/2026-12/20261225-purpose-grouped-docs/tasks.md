---
id: TASKS-purpose-grouped-docs
spec: SPEC-purpose-grouped-docs
plan: PLAN-purpose-grouped-docs
---

# Task Breakdown for `SPEC-purpose-grouped-docs`

## Phase 1. Map the baseline
- [x] **Task 1**: Pin source and destination inventory, exact layout grammar, archive and root selection tests.
  - **_Boundary**: `packages/devkit-docs/`, `packages/devkit-dist/src/devkit_dist/base/docs_layout.py`
  - _Requirements: AC-01, AC-02, AC-06_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit`

## Phase 2. Prepare readers
- [x] **Task 2**: Exercise readers, work transitions, selection and refusal before moving files.
  - **_Boundary**: `packages/devkit-docs/`, `packages/devkit-development/`, `packages/devkit-dist/`, `packages/devkit-agt/`, `libs/`, `extensions/`, `scripts/`, `tools/devkit-dev/`, `tests/`, `models/`, `bundles/`
  - _Requirements: AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `just test-affected`

## Phase 3. Switch live paths
- [x] **Task 3**: Switch mapped owners with their links, selected seeds, guidance, patterns and consumers.
  - **_Boundary**: `docs/`, `packages/devkit-docs/`, `packages/devkit-development/`, `packages/devkit-dist/`, `packages/devkit-agt/`, `extensions/`, `bundles/`, `libs/`, `models/`, `scripts/`, `tools/devkit-dev/`, `tests/`, `guides/`, `.devkit/config.toml`, `.devkit/installation.json`, `AGENTS.md`, `README.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-06_
  - **Verification**: `uv run devkit sync --check` and `uv run devkit rules check`

## Phase 4. Verify recovery and selection
- [x] **Task 4**: Compare the trial key, migration recovery, installed behavior, affected checks and E2E.
  - **_Boundary**: `packages/devkit-docs/tests/`, `packages/devkit-development/tests/`, `packages/devkit-dist/tests/`, `extensions/`, `tests/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `just test-affected --tier all`, `just lint-check` and `just check`

## Phase 5. Apply the returned installation contract
- [x] **Task 5**: Keep grouped paths alone in live documents, work, Viewer and seeds. Test old and mixed write refusal, grouped retries and history. Reflect the revised contract.
  - **_Boundary**: `packages/devkit-docs/`, `packages/devkit-development/`, `packages/devkit-dist/`, `packages/devkit-agt/`, `extensions/`, `bundles/`, `scripts/`, `tools/devkit-dev/`, `libs/`, `models/`, `tests/`, `docs/`, `guides/`, `README.md`, `AGENTS.md`, `.devkit/config.toml`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: `just test-affected --tier all`, `just lint-check`, `just check`, Viewer suite, sync and governance checks.
