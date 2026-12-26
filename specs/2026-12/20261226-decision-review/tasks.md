---
id: TASKS-decision-review
spec: SPEC-decision-review
plan: PLAN-decision-review
---

# Task Breakdown: `SPEC-decision-review` Compare a change with the human decision behind it

Contract-marked tests name rules, so Task 1 writes the capability rules its tests check.

- [x] **Task 1**: The section, its five readers, the capability rules and the tests
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/adaptive-dev/references/tiers.md`, `packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`, `packages/devkit-development/tests/integration/bundles/spec/test_review_plan_completeness_guidance.py`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-08_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles`
- [x] **Task 2**: The scripts and prompts of the two runs, each export built once and searched for telltale text
  - **_Boundary**: `specs/2026-12/20261226-decision-review/`
  - _Requirements: AC-07_
  - **Verification**: `bash .devkit/transient/probe/<run>.sh <empty target path>` exits `0` for both runs
- [x] **Task 3**: The lookup of an unadopted record with its test, and the declaration in both ADRs
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`, `docs/decisions/records/2026-12/20261226-decision-context.md`, `docs/decisions/records/2026-11/20261102-delivery-classification.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-09_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`; `uv run devkit rules check docs/decisions/records`
