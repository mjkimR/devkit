---
id: TASKS-decision-discovery
spec: SPEC-decision-discovery
plan: PLAN-decision-discovery
---

# Task Breakdown for `SPEC-decision-discovery`

- [x] **Task 1**: Trace effects to source clauses in SDD guidance and exercise discovery, gaps and the brief.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-plan/SKILL.md`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py` and the paired replay.
- [x] **Task 2**: Keep standalone Intent searches lexical through retries and exercise both model environments.
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/intent-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-03_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_intent_guidance.py`
