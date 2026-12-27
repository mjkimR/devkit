---
id: TASKS-essential-moonshot
spec: SPEC-essential-moonshot
plan: PLAN-essential-moonshot
---

# Task Breakdown for SPEC-essential-moonshot

## Wave 1

- [x] [T-01] Move the skill into essential and rename its designer.
  - **_Boundary**: `bundles/devkit-essential/pyproject.toml`, `bundles/devkit-essential/src/devkit_essential/bundles/`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_

- [x] [T-02] Verify selection, independence and role migration.
  - **_Boundary**: `bundles/devkit-essential/tests/integration/bundles/essential/`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_

- [x] [T-03] Update downstream role dispatch and its expectations.
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/direction-axes.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/subagents/planning-worker.md`, `packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py`, `packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py`, `packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles/spec/test_planning_citation_guidance.py packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py packages/devkit-development/tests/integration/bundles/test_settled_decisions_lookup.py packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `d3907adffa425288ae5340a2b4a62f27c24dfaa9`, observed base `34fb68195a4d15728d2826bfe245ac1417c7e1a4`.
Tasks T-01, T-02 and T-03.

1. T-01 moved the entry and renamed the designer. T-02 tested selection and upgrade.
   T-03 updated development callers and consumer tests. The Host synced `.devkit/installation.json`.
   The combined emulated-host diff matched the assigned scopes. HEAD and index stayed fixed during dispatch.
2. No behavioral deviations. The skill and the designer use distinct asset IDs within essential.
   The Host updated the documentation and migration guide alongside the source. The staged rules\n   require moving the three document entrypoints that reference retired files in the same commit.
3. Lint, type checks, Essential and caller tests, the installed-consumer E2E, full affected selection and wheel build passed.
   Project and global upgrade probes verified the old selection must be removed through the CLI.
4. No outstanding issues.
5. Ready for independent review.
