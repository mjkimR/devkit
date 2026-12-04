---
id: TASKS-planning-citation-guidance
spec: SPEC-planning-citation-guidance
plan: PLAN-planning-citation-guidance
---

# Task Breakdown: `SPEC-planning-citation-guidance` Planning guidance for decisions no question carried and citations of a dependency still in Planning

## Phase 1: Guidance

- [x] **Task 1**: Planning reference wording for both changes, its guidance test and the sync outputs
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-04_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py` and `uv run devkit sync --check`

## Phase 2: Living Spec

- [x] **Task 2**: Contract statements in the delivery capabilities
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md`
  - _Requirements: AC-03_
  - **Verification**: `uv run devkit rules check --ci --base c4f84c8f9`
