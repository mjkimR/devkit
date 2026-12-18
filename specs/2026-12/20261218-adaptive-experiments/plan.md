---
id: PLAN-adaptive-experiments
spec: SPEC-adaptive-experiments
---

# Technical Plan for `SPEC-adaptive-experiments`

## 1. Constitution & Invariant Review

No conflicts. At d2e315909, `CAP-DLV-adaptive-development#goal-pursuit` already requires continued useful work.
Assume the Comparable gains draft in `PROP-adaptive-experiments-target` extends the existing rule in place to keep one owner.
Trace all ten outcomes of `ADR-adaptive-trial-evidence` to the resulting rules.

## 2. Architecture Overview & Impact

- Design (US-1, AC-01–04, AC-06–07). Extend the routed evidence reference in devkit-adaptive. Keep the baseline, current best and target distinct. Put selection before verification so rerun instructions identify the winner.
- Domain (US-1, US-2). `CAP-DLV-adaptive-development#iteration-scope` still bounds method changes. Check that E1 preserves the match set. No identity or goal changes.
- Operations (US-2, AC-05). Reuse `CAP-DLV-adaptive-development#useful-recovery-facts` for a counterexample with a retry condition. E4 checks resume without a transcript. No schema, actor or recovery route changes.
- The adaptive package and deployment boundaries in `ARCH-05-1-containers`, `ARCH-05-2-components` and `ARCH-07-deployment` still hold at d2e315909. The existing optional skill ships the reference with no extra dependency, feature edge or output.

## 6. Verification & Test Plan

Check projection and routing with the adaptive bundle integration suite. Walk E1–E6 in `UC-advance-an-idea` against that deployed entry, distinguishing synthetic cases from actions observed.
Use a controlled search fixture with the candidate disabled and enabled at the same head.
Check both complete match sets before alternating whole-command timings under a fixed bound and confirm on another tree.
Compare the instructions with the pre-edit reference for coverage of displaced costs and ties.
Run `just lint-check`, `just check`, `just test-affected --base bc95fe871`, rules and sync checks.
