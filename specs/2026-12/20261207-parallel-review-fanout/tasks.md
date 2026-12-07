---
id: TASKS-parallel-review-fanout
spec: SPEC-parallel-review-fanout
plan: PLAN-parallel-review-fanout
---

# Task Breakdown: `SPEC-parallel-review-fanout` Parallel lens fan-out for review and challenge roles

## Phase 1: Implementation

- [x] **Task 1.1**: Lens section in the review loop reference, with the effort, `spec-review` and `spec-sync` routes and their tests
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/, packages/devkit-spec/tests/integration/bundles/spec/
  - _Requirements: AC-03, AC-04, AC-05, AC-06, AC-10_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py packages/devkit-spec/tests/integration/bundles/spec/test_bundle_budgets.py`
- [x] **Task 1.2**: Lens batch snapshot and lens brief in `spec-delegate`, with tests
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/, packages/devkit-spec/tests/integration/bundles/spec/
  - _Requirements: AC-07, AC-08_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_backlog_roles_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_bundle_budgets.py`
- [x] **Task 1.3**: Reviewer and worker role contracts accept lens leaves, with tests and the projected agent files
  - **_Boundary**: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/code-reviewer.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/challenger.md, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/development-worker.md.jinja, packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/planning-worker.md.jinja, packages/devkit-spec/tests/integration/bundles/spec/, .devkit/installation.json (sync output)
  - _Requirements: AC-09, AC-10, AC-11_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py packages/devkit-spec/tests/integration/bundles/spec/test_wave_dispatch_guidance.py && uv run devkit sync --check`
- [x] **Task 1.4**: Capability rule drafts delivered into the delivery capabilities
  - **_Boundary**: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md, docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - _Requirements: AC-01, AC-02_
  - **Verification**: `uv run devkit rules check docs/capabilities/delivery`
