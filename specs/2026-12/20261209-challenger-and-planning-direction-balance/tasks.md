---
id: TASKS-challenger-and-planning-direction-balance
spec: SPEC-challenger-and-planning-direction-balance
plan: PLAN-challenger-and-planning-direction-balance
---

# Task Breakdown: `SPEC-challenger-and-planning-direction-balance` Overhaul Challenger and Balance Planning Direction Criteria

## Phase 1: Implementation

- [x] **Task 1**: Bidirectional challenger, declared-supersession severity and the necessity lens, with guidance tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/roles/challenger.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/lens-fan-out.md`, `packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py`, `packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py`
  - _Requirements: AC-01, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py packages/devkit-spec/tests/integration/bundles/spec/test_effort_procedure.py packages/devkit-spec/tests/integration/bundles/spec/test_review_fanout_guidance.py`
- [x] **Task 2**: Direction-axes reference, Planning routing, tradeoff question and options, and the user-only answer, with guidance tests
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/direction-axes.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/planning.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/worker-records.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/SKILL.md.jinja`, `packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py`
  - _Requirements: AC-02, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_planning_citation_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_answer_decider_guidance.py packages/devkit-spec/tests/integration/bundles/spec/test_bundle_budgets.py`
- [x] **Task 3**: Symmetric decision-writing prompts, with guidance tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/decision-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py`
  - _Requirements: AC-07_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py packages/devkit-docs/tests/integration/bundles/docs/test_decision_template.py`
- [x] **Task 4**: Minimal and target premises in discovery and the idea challenger, with guidance tests
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery/SKILL.md`, `packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery/roles/idea-challenger.md`, `packages/devkit-catalog/tests/integration/bundles/test_deep_research.py`
  - _Requirements: AC-08_
  - **Verification**: `uv run pytest packages/devkit-catalog/tests/integration/bundles/test_deep_research.py`
- [ ] **Task 5**: Projection, Living Spec rules and ADR traces
  - **_Boundary**: `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`, `docs/capabilities/delivery/CAP-DLV-idea-discovery.md`, `docs/decisions/2026-12/20261209-bidirectional-planning-criticism.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-09_
  - **Verification**: `uv run devkit sync --check` and `uv run devkit rules check`
