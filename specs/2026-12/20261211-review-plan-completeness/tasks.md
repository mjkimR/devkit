---
id: TASKS-review-plan-completeness
spec: SPEC-review-plan-completeness
plan: PLAN-review-plan-completeness
---

# Task Breakdown: `SPEC-review-plan-completeness` Plan and Task Completeness Verification in Code Review

## Phase 1: Implementation

- [x] **Task 1**: Final review procedure, reviewer role, lens row and reason location, with guidance tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-review/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/code-reviewer.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/lens-fan-out.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/workflows/sdd-spec-feature.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py`
  - _Requirements: AC-01, AC-02, AC-05, AC-06, AC-08_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py`
- [x] **Task 2**: Omission severity, disclosure and the wave-handoff carry, with guidance tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`
  - _Requirements: AC-03, AC-04, AC-08_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py packages/devkit-spec/tests/integration/bundles/spec/test_bundle_budgets.py`
- [x] **Task 3**: Living Spec rules and text, and the projected bundle
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`, `docs/designs/delivery/DESIGN-spec-wave-execution/design.md`, `docs/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-07_
  - **Verification**: `uv run devkit sync --check` and `uv run devkit rules check`
