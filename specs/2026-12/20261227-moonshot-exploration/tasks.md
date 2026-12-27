---
id: TASKS-moonshot-exploration
spec: SPEC-moonshot-exploration
plan: PLAN-moonshot-exploration
---

# Task Breakdown for SPEC-moonshot-exploration

## Wave 1

- [x] [T-01] Give each ambitious design a bounded path to a comparable result and test the instructions.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/moonshot.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/moonshot/references/core.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/moonshot/SKILL.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/moonshot-designer.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `8a1a69a1cd819f80c763acf7c64f10516809b99e`, observed base `798557d859d6c25efc97327ab561f2f07baaebe2`.
Task T-01.

1. Updated the common design and experiment instructions, standalone skill, designer body and corresponding tests.
   Project sync refreshed `.devkit/installation.json`.
2. No deviations. A single experimenter per designer takes the probe through candidate development within budget.
3. Lint, type checks, Essential and affected tests, hygiene, sync and wheel parity passed. By inspection,
   early conventional success preserves exploration, a disproved mechanism stops that line and a promising
   unfinished result at the cap needs a new budget. These checks do not measure live model performance.
4. No outstanding issues.
5. Ready for review.
