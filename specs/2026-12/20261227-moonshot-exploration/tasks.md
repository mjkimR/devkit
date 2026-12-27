---
id: TASKS-moonshot-exploration
spec: SPEC-moonshot-exploration
plan: PLAN-moonshot-exploration
---

# Task Breakdown for SPEC-moonshot-exploration

## Wave 1

- [ ] [T-01] Give each ambitious design a bounded path to a comparable result and test the instructions.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/moonshot.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/moonshot/references/core.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/moonshot/SKILL.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/moonshot-designer.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
