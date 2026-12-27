---
id: TASKS-moonshot-intensity
spec: SPEC-moonshot-intensity
plan: PLAN-moonshot-intensity
---

# Task Breakdown for SPEC-moonshot-intensity

## Wave 1

- [ ] [T-01] Resolve user-selected competition budgets and stop conditions in the standalone skill and test the contract.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/moonshot/SKILL.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
