---
id: TASKS-generic-subagents
spec: SPEC-generic-subagents
plan: PLAN-generic-subagents
---

# Task Breakdown: `SPEC-generic-subagents` Generic development subagents in the docs bundle

## Phase 1: Bundles

- [x] **Task 1.1**: Generic subagents, the `doc-writer` role file and its route in the `docs` bundle; the `devkit`
  bundle ships no subagent; bundle tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/tests/`, `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/`, `packages/devkit-dist/tests/`, `packages/devkit-docs/README.md` (scope extension: the package README restates the docs core bundle contents that this task changes, CAP-DOCS-document-model Document asset distribution)
  - _Requirements: AC-01, AC-02, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs packages/devkit-dist/tests/integration/features/distribution/test_guide_bundle.py`
- [x] **Task 1.2**: Spec role files replace the moved spec subagents; `spec-delegate` spawns a role file's subagent;
  spec bundle tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`, `packages/devkit-spec/tests/`
  - _Requirements: AC-03, AC-09_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec`
- [x] **Task 1.3**: Catalog README note and stop-cause text naming the `docs` bundle
  - **_Boundary**: `packages/devkit-catalog/`
  - _Requirements: AC-10_
  - **Verification**: `uv run pytest packages/devkit-catalog/tests/integration/bundles`

## Phase 2: Workflow and sync

- [x] **Task 2.1**: Role vocabulary reads role files, `[DELEGATE]` names the subagent, `validate` reports role-file
  conflicts and unknown subagents; workflow tests
  - **_Boundary**: `packages/devkit/src/devkit_agt/features/workflow/`, `packages/devkit/tests/`
  - _Requirements: AC-06, AC-07_
  - **Verification**: `uv run pytest packages/devkit/tests/integration/features/workflow/test_parity.py`
- [x] **Task 2.2**: A subagent moves between bundles in one sync
  - **_Boundary**: `packages/devkit-dist/tests/integration/features/distribution/test_subagent_move.py`
  - _Requirements: AC-08_
  - **Verification**: `uv run pytest packages/devkit-dist/tests/integration/features/distribution/test_subagent_move.py`
- [x] **Task 2.3**: Synchronize this repository onto the moved assets
  - **_Boundary**: `.devkit/installation.json`
  - _Requirements: AC-11_
  - **Verification**: `uv run devkit sync --check && uv run devkit workflow validate`
