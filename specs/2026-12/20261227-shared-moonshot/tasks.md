---
id: TASKS-shared-moonshot
spec: SPEC-shared-moonshot
plan: PLAN-shared-moonshot
---

# Task Breakdown: `SPEC-shared-moonshot` Shared moonshot exploration and explicit skill

## Wave 1

- [ ] [T-01] Share the caller guidance and strengthen the designer contract.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/moonshot.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/moonshot.md`, `bundles/devkit-essential/src/devkit_essential/bundles/moonshot/bundle/skills/moonshot/references/core.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py_
- [ ] [T-02] Register the document and optional skill, implement competition and verify projection.
  - **_Boundary**: `bundles/devkit-essential/pyproject.toml`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `bundles/devkit-essential/src/devkit_essential/bundles/moonshot/__init__.py`, `bundles/devkit-essential/src/devkit_essential/bundles/moonshot/bundle/bundle.toml`, `bundles/devkit-essential/src/devkit_essential/bundles/moonshot/bundle/skills/moonshot/SKILL.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_global_eligibility.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`
  - _Requirements: AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
- [ ] [T-03] Connect existing callers and verify their routing.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/product-review/references/orchestration.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_product_review_skill.py`, `packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py_
