---
id: TASKS-context-corrections
spec: SPEC-context-corrections
plan: PLAN-context-corrections
---

# Tasks for `SPEC-context-corrections`

- [x] **Task 1**: Correct live child bindings and protect effective reads and replacements
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/src/devkit_dist/features/project/models/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/tests/unit/features/project/test_working_context.py`, `packages/devkit-dist/tests/e2e/cli/test_working_context.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`, `packages/devkit-dist/README.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-dist/tests -k "working_context or test_context"`

- [ ] **Task 2**: Route changes and verify result reuse with or without notes
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `packages/devkit-development/README.md`, `.devkit/installation.json`
  - _Requirements: AC-01, AC-04, AC-05_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_working_context.py`
