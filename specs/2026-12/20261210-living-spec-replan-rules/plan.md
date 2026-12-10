---
id: PLAN-living-spec-replan-rules
spec: SPEC-living-spec-replan-rules
---

# [PLAN-living-spec-replan-rules] Living Spec states the re-plan loop reset and the moonshot adopted count

## 1. Constitution & Invariant Review

None. Both changes restate landed bundle guidance (`ADR-review-loop` for the loop) in existing capability rules; no
architecture `MUST` changes and no ADR is needed.

## 2. Architecture Overview & Impact

- `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` (AC-01): reword the sentence on the
  answer fold so it also says a re-plan the Host orders after the review criteria changed starts a fresh loop at
  round 1 under the same recovery and fold rules. Rewording an existing rule keeps rule numbers stable.
- `CAP-DLV-proposal-planning#moonshot-record` (AC-02): reword the rule to define `<m>` and `<k>` with planning.md's
  wording, `<k>` written `<direct>+pending` while raised divergences are open.
- Living Spec impact: only these two rules. Design, domain and operations documents are unaffected: no structure,
  term or procedure changes beyond the restated guidance.

## 3. Verification & Test Plan

- `uv run devkit docs show` on both rule IDs shows the new text (AC-01, AC-02).
- `uv run devkit rules check`, `uv run devkit generated check`, `git diff --check` and `just test-affected`.
