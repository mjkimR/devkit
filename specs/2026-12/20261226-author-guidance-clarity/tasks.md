---
id: TASKS-author-guidance-clarity
spec: SPEC-author-guidance-clarity
plan: PLAN-author-guidance-clarity
---

# Task Breakdown for `SPEC-author-guidance-clarity`

## Implementation

- [x] **Task 1**: Pin nested exclusions alongside existing H2 and omitted handoff cases.
  - **_Boundary**: `packages/devkit-development/tests/integration/features/proposals/test_proposal_handoff.py`
  - _Requirements: AC-03_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/features/proposals/test_proposal_handoff.py`
- [x] **Task 2**: Show the optional heading in both prompts and check the resulting sections.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/features/proposals/usecases/scaffold.py`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md`, `packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/features/proposals/test_proposal_scaffold.py packages/devkit-development/tests/integration/features/proposals/test_proposal_handoff.py`
- [x] **Task 3**: Shorten the shared instruction and measure its remaining byte budget.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_terminology_guidance.py`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs` and `wc -c packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_terminology_guidance.py`, `.devkit/installation.json` (sync output)
