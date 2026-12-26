---
id: TASKS-project-steering-reading
spec: SPEC-project-steering-reading
plan: PLAN-project-steering-reading
---

# Tasks for `SPEC-project-steering-reading`

## Implementation

- [x] **Task 1**. Protect grouped lookup and background compatibility with free prose.
  - **_Boundary**: `packages/devkit-docs/tests/integration/features/documents/test_choices.py`, `packages/devkit-docs/tests/integration/features/documents/test_context_documents.py`
  - _Requirements: AC-01_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/features/documents/test_choices.py packages/devkit-docs/tests/integration/features/documents/test_context_documents.py -k project_goals`
- [x] **Task 2**. Teach project authors and route direction setters to the shared reading procedure with guidance tests.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, `packages/devkit-development/tests/integration/bundles/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/tests/integration/bundles/docs/test_steering_guidance.py`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles packages/devkit-docs/tests/integration/bundles/docs/test_steering_guidance.py` and the scenario walkthroughs in plan §6.
