---
id: TASKS-essential-moonshot
spec: SPEC-essential-moonshot
plan: PLAN-essential-moonshot
---

# Task Breakdown for SPEC-essential-moonshot

## Wave 1

- [ ] [T-01] Move the skill into essential and rename its designer.
  - **_Boundary**: `bundles/devkit-essential/pyproject.toml`, `bundles/devkit-essential/src/devkit_essential/bundles/`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_

- [ ] [T-02] Verify selection, independence and role migration.
  - **_Boundary**: `bundles/devkit-essential/tests/integration/bundles/essential/`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_

- [ ] [T-03] Update downstream role dispatch and its expectations.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/direction-axes.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/planning-worker.md`, `packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`, `packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py_
