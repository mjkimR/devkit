---
id: TASKS-moonshot-intensity
spec: SPEC-moonshot-intensity
plan: PLAN-moonshot-intensity
---

# Task Breakdown for SPEC-moonshot-intensity

## Wave 1

- [x] [T-01] Resolve user-selected competition budgets and stop conditions in the standalone skill and test the contract.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/moonshot/SKILL.md`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `cd4526f6fb375e9df03bd2384431b4458169a9c6`, observed base `9a9ee93362fbe656c98edae4feb3f2a8ac3e414e`.
Task T-01.

1. Changed only the standalone Moonshot skill and its integration test.
2. No deviations. Explicit settings override the corresponding presets. A selected maximum permits early success.
3. Essential tests, lint, types, affected checks, sync and hygiene passed. By inspection, three conventional
   attempts plus five pairs require thirteen assignments. One designer alone replaces only that count.
   A later unsuccessful round leaves earlier verified candidates eligible under the fixed ranking.
4. The checks cover published instructions and projections. No live competition ran.
5. Ready for review.
