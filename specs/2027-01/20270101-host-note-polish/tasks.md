---
id: TASKS-host-note-polish
spec: SPEC-host-note-polish
plan: PLAN-host-note-polish
---

# Task breakdown for `SPEC-host-note-polish`

- [x] **Task 1** Capture validated work once and project compact summaries with CLI and process checks.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/src/devkit_dist/features/project/services/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/models/working_context.py`, `packages/devkit-dist/tests/unit/features/project/test_working_context.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`, `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07_
  - **Verification**: `uv run pytest packages/devkit-dist/tests -k 'working_context or test_context'`
- [x] **Task 2** Exercise installed Host instructions, check retirement order and document migration.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/tests/integration/bundles/test_context_retirement.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `guides/MIGRATION.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-05, AC-06, AC-07, AC-08, AC-09_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles -k 'working_context or context_retirement'` and compare migration with package registrations.
