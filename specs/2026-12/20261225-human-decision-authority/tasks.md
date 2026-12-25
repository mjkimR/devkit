---
id: TASKS-human-decision-authority
spec: SPEC-human-decision-authority
plan: PLAN-human-decision-authority
---

# Task breakdown for `SPEC-human-decision-authority`

## Implementation

- [x] **Task 1**: Teach how to determine who may change a commitment and exercise the delivered instruction.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06_
  - **Verification**: Apply `MAT-authority-cases` under both owners, run `uv run devkit sync --check` and `uv run pytest packages/devkit-docs/tests/integration/bundles/docs`.
