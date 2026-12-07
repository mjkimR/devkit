---
id: TASKS-docs-bundle-test-ownership
spec: SPEC-docs-bundle-test-ownership
plan: PLAN-docs-bundle-test-ownership
---

# Task Breakdown: `SPEC-docs-bundle-test-ownership` Move docs bundle guidance tests to devkit-docs

## Phase 1: Implementation
- [x] **Task 1.1**: Add the docs bundle text helper and move the docs guidance tests of the writing, formal document,
  terminology, UX, steering and milestone template groups, splitting the mixed ones
  - **_Boundary**: `packages/devkit-docs/tests/support/docs_support/bundle_text.py`,
    `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py`,
    `packages/devkit-docs/tests/integration/bundles/docs/test_formal_doc_checkpoints_guidance.py`,
    `packages/devkit-docs/tests/integration/bundles/docs/test_terminology_guidance.py`,
    `packages/devkit-docs/tests/integration/bundles/docs/test_ux_guidance.py`,
    `packages/devkit-docs/tests/integration/bundles/docs/test_steering_guidance.py`,
    `packages/devkit-docs/tests/integration/bundles/docs/test_milestone_template.py`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_terminology_guidance.py`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_ux_guidance.py`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_steering_guidance.py`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_completion_guidance.py`,
    `packages/devkit-spec/tests/e2e/package/test_package.py`
  - _Requirements: AC-01, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs packages/devkit-spec/tests/integration/bundles packages/devkit-spec/tests/e2e/package`
- [x] **Task 1.2**: Move the docs generic subagent host and projection tests out of the spec role contract tests
  - **_Boundary**: `packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py`,
    `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`
  - _Requirements: AC-01, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_generic_subagents.py packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`
- [x] **Task 1.3**: Resolve every bundle-relative path of `spec_support.bundle_text.raw` in the spec bundle only
  - **_Boundary**: `packages/devkit-spec/tests/support/spec_support/bundle_text.py`
  - _Requirements: AC-02_
  - **Verification**: `uv run pytest packages/devkit-spec/tests`
- [x] **Task 1.4**: Resolve the source feedback with its disposition
  - **_Boundary**: `specs/2026-12/20261207-decision-trace-rule-id/feedback/docs-bundle-guidance-pinned-from-spec-tests.md`
  - _Requirements: AC-05_
  - **Verification**: `uv run devkit docs list feedback --status resolved -n 0` lists `FB-docs-bundle-guidance-pinned-from-spec-tests`
