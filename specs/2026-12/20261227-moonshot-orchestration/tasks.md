---
id: TASKS-moonshot-orchestration
spec: SPEC-moonshot-orchestration
plan: PLAN-moonshot-orchestration
---

# Task Breakdown for SPEC-moonshot-orchestration

## Wave 1

- [x] [T-01] Reuse orchestration in the standalone competition and test projection and precedence.
  - **_Boundary**: `bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/moonshot/`, `bundles/devkit-essential/tests/integration/bundles/essential/test_moonshot_skill.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_skills_preset.py`, `bundles/devkit-essential/tests/integration/bundles/essential/test_global_eligibility.py`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest bundles/devkit-essential/tests_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `f000bdb7525d1d28a5c7dc073bc877beaf54064d`, observed base `e2d80f8659a14aade70f76fc84569eaa98d6ab14`.
Task T-01.

1. The skill carries the original stance and its five linked patterns. It reads the stance alongside
   the existing design guidance and specifies which competition rules prevail. Tests cover both scopes.
2. No scope deviations. The default caller and designer are unchanged.
3. Essential tests, affected tests, lint, types, hygiene, sync and wheel parity passed.
   By inspection, one slot queues the four assignments starting with the designer.
   A deep round still reserves two independent probes, even when an early conventional fix passes.
4. No outstanding issues. The schedule check covered guidance, not live model performance.
5. Ready for review.
