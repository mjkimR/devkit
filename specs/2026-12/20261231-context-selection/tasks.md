---
id: TASKS-context-selection
spec: SPEC-context-selection
plan: PLAN-context-selection
---
# Task breakdown for `SPEC-context-selection`

## Phase 1. Implementation

- [x] **Task 1**: Implement private discovery, explicit selection, collision reporting and conditional retirement with CLI and storage tests.
  - **_Boundary**: `packages/devkit-dist/src/devkit_dist/features/project/cli.py`, `packages/devkit-dist/src/devkit_dist/features/project/usecases/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/repositories/working_context.py`, `packages/devkit-dist/src/devkit_dist/features/project/models/working_context.py`, `packages/devkit-dist/tests/unit/features/project/test_working_context.py`, `packages/devkit-dist/tests/integration/features/project/test_context_store.py`, `packages/devkit-dist/tests/integration/cli/test_context.py`, `packages/devkit-dist/tests/e2e/cli/test_working_context.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-dist/tests -k "working_context or context_store or test_context"`

- [ ] **Task 2**: Ship and verify recovery and close guidance in both approaches.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/AGENTS.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/working-context.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/delegation.md`, `packages/devkit-development/tests/integration/bundles/test_working_context.py`, `packages/devkit-development/tests/support/spec_support/context_spans.tsv`, `packages/devkit-development/README.md`, `packages/devkit-dist/README.md`, `.devkit/installation.json (sync output)`
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_working_context.py`
