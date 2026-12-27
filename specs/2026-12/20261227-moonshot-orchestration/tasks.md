---
id: TASKS-moonshot-orchestration
spec: SPEC-moonshot-orchestration
plan: PLAN-moonshot-orchestration
---

# Task Breakdown for SPEC-moonshot-orchestration

## Wave 1

- [ ] [T-01] Reuse orchestration in the standalone competition and test projection and precedence.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/moonshot/`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_skills_preset.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_global_eligibility.py`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
