---
id: TASKS-shared-moonshot
spec: SPEC-shared-moonshot
plan: PLAN-shared-moonshot
---

# Task Breakdown: `SPEC-shared-moonshot` Shared moonshot exploration and explicit skill

## Wave 1

- [x] [T-01] Share the caller guidance and strengthen the designer contract.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/moonshot.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/subagents/moonshot.md`, `bundles/devkit-essential/src/devkit_essential/bundles/moonshot/bundle/skills/moonshot/references/core.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_subagent.py_
- [x] [T-02] Register the document and optional skill, implement competition and verify projection.
  - **_Boundary**: `bundles/devkit-essential/pyproject.toml`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/bundle.toml`, `bundles/devkit-essential/src/devkit_essential/bundles/moonshot/__init__.py`, `bundles/devkit-essential/src/devkit_essential/bundles/moonshot/bundle/bundle.toml`, `bundles/devkit-essential/src/devkit_essential/bundles/moonshot/bundle/skills/moonshot/SKILL.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_essential_bundle.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_global_eligibility.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py`
  - _Requirements: AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
- [x] [T-03] Connect existing callers and verify their routing.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/orchestrate/SKILL.md`, `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/product-review/references/orchestration.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_orchestrate_skill.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_product_review_skill.py`, `packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `24bb72e437237d450276b3a264d2c539c012ecea`, observed base `9d3a471bd2f5e8cec164238831cd35a030156060`.
Tasks T-01, T-02 and T-03.

1. Changes match each task's listed files. The Host ran sync for `.devkit/installation.json`.
   The emulated host allowed a combined scope comparison only. HEAD and index stayed fixed during dispatch.
2. The designer and the explicit skill share their name across bundles. The test for references to other skills
   distinguishes that role and its managed document from explicit skill calls.
3. Lint, types, the combined essential and planning tests (232 passed), the full affected selection,
   wheel build, isolated wheel installation and skill selection passed. Release tests required the recipe's uv.
4. No outstanding issues or expected failures.
5. Ready for whole-change review.
