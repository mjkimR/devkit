---
id: TASKS-intent-decision-source
spec: SPEC-intent-decision-source
plan: PLAN-intent-decision-source
---

# Task breakdown for `SPEC-intent-decision-source`

## Phase 1. Authoring and delivery

- [x] **Task 1**: Record the change and update authoring instructions, templates and both source and trace tests
  - **_Boundary**: `docs/decisions/records/`, `docs/direction/intents/documents/`, `docs/behavior/capabilities/documents/`, `docs/reference/background/glossary.md`, `docs/reference/development/reference/docs.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`, `packages/devkit-docs/tests/integration/bundles/docs/`
  - _Requirements: AC-01, AC-02, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py`
- [x] **Task 2**: Carry the decision through Planning and delivery and verify retention without a PADR
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/`, `packages/devkit-development/tests/integration/bundles/`, `packages/devkit-development/tests/integration/features/proposals/test_proposal_handoff.py`, `docs/behavior/capabilities/delivery/`, `docs/behavior/capabilities/harness/`, `docs/behavior/usecases/`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`
