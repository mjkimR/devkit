---
id: TASKS-decision-trace-rule-id
spec: SPEC-decision-trace-rule-id
plan: PLAN-decision-trace-rule-id
---

# Task Breakdown: `SPEC-decision-trace-rule-id` Cite rules by ID in the decision-writing trace example

## Phase 1: Implementation
- [x] **Task 1.1**: Cite the restated capability rule by rule ID in the decision guidance and template, with the
  pinning test and projected copies
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/decision.md`, `.devkit/installation.json` (sync output), `packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py` (scope extension: the only test that pins the decision-writing trace example and decision template trace line of AC-01 and AC-02, which the payload directs to update; it tests the docs bundle text from the devkit-spec test tree)
  - _Requirements: AC-01, AC-02, AC-03_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py packages/devkit-docs/tests/integration/bundles/docs` and `uv run devkit sync --check`
