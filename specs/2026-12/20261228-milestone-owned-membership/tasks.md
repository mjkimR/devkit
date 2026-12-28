---
id: TASKS-milestone-owned-membership
spec: SPEC-milestone-owned-membership
plan: PLAN-milestone-owned-membership
---

# Task breakdown for `SPEC-milestone-owned-membership`

## Implementation

- [x] **Task 1** Validate milestone lists, graph edges and external references with regression tests for scratchpad mentions and structured change paths.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/`, `packages/devkit-docs/src/devkit_docs/features/governance/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/`, `packages/devkit-docs/tests/`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests` and document graph tests.
- [x] **Task 2** Remove consumed membership safely from workspace and handoff paths and update hygiene checks.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/`, `packages/devkit-docs/tests/`, `packages/devkit-development/src/devkit_spec/features/governance/`, `packages/devkit-development/tests/`
  - _Requirements: AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests packages/devkit-development/tests -k 'workspace or handoff or hygiene'`
- [x] **Task 3** Remove proposal-side authoring and update development lifecycle callers and tests.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/features/proposals/`, `packages/devkit-development/src/devkit_spec/features/delivery/cli/proposals.py`, `packages/devkit-development/src/devkit_spec/base/errors.py`, `packages/devkit-development/src/devkit_adaptive/`, `packages/devkit-development/tests/`
  - _Requirements: AC-01, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests -k 'proposal or milestone or handoff'`
- [x] **Task 4** Derive viewer membership from milestones and verify existing display behavior.
  - **_Boundary**: `extensions/devkit-viewer/frontend/`, `extensions/devkit-viewer/src/devkit_viewer/`, `extensions/devkit-viewer/tests/`, `tools/devkit-dev/src/devkit_dev/bundle/skills/viewer-verify/scripts/fixture.sh`, `tools/devkit-dev/tests/integration/test_viewer_archive_parity.py`
  - _Requirements: AC-01, AC-05_
  - **Verification**: `just viewer check`, `just viewer test` and the frontend check.
- [x] **Task 5** Provide migration steps and migrate current and historical Markdown while preserving scratchpad mentions and structured target paths.
  - **_Boundary**: `guides/MIGRATION.md`, `docs/behavior/`, `docs/direction/`, `docs/reference/`, `docs/system/`, `docs/decisions/`, `docs/work/roadmap/README.md`, `docs/_archive/`, `specs/`
  - _Requirements: AC-01, AC-03, AC-04_
  - **Verification**: `uv run devkit rules check docs`
- [x] **Task 6** Update source templates and guidance for creation, lookup, transfer and closure and test rendered instructions.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, `packages/devkit-development/tests/integration/bundles/`, `packages/devkit-docs/tests/integration/bundles/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles packages/devkit-docs/tests/integration/bundles` and `uv run devkit rules check`
