---
id: FB-review-loop-count-after-criteria-change
title: Review-loop count puts a re-plan's first challenger round past the cap
scope: repo
kind: question
category: spec-ambiguity
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md (section 1 Count, section 4)
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-review-loop-count-after-criteria-change] Review-loop count puts a re-plan's first challenger round past the cap

## 1. Friction / Question (friction, question)

- **Context**: A `high` Planning turn re-planned a whole proposal after the challenger role's criteria changed; turn
  1's loop had ended clean at round 4 (the cap round) under the old criteria. Related resolved record:
  `FB-review-loop-round-count-across-procedure-change` (unmarked rounds predating the markers).
- **Expectation**: The reference says whether a whole-proposal re-plan under changed review criteria starts a fresh
  loop or continues the count.
- **Actual**: "A Planning turn that folds answers into a reviewed proposal continues the same loop with a new batch;
  a new worker or session resets nothing." The re-plan's first fresh whole-scope round is therefore round 5, past the
  cap, with only the one further answer-fold round of section 4 available before a blocker.
- **Workaround (or Interpretation Chosen)**: Treated round 5 as the answer-fold recovery round named by the `answer`
  envelope; round 6 found only defects whose fixes met section 2, so the loop ended by self-verification. A round 6
  batch needing another round would have forced a problem record on a proposal whose review had just restarted.
- **Suggestion**: State whether a re-plan the Host orders under changed review criteria opens a fresh loop (round 1)
  or continues the count, and how the cap applies to it.

## Evidence

```text
PROP-host-only-delivery-model envelopes: challenger-04 "round 4; ... loop ends"; challenger-05 "round 5;" (whole
re-planned proposal); challenger-06 "round 6;"; reverify-06 ends by section 2 self-verification.
```

- **Disposition**: dev-spec-guidance-hygiene (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec/references/review-loop.md`): by the user's decision, a re-plan the Host orders after the review criteria changed starts a fresh loop at round 1; the recovery and fold rules are unchanged; verified by review of the diff.
