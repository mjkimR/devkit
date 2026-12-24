---
id: ADR-adaptive-trial-selection
title: Compare adaptive trials before integration
summary: "For competing adaptive trials, we use bounded direct assignments and independent comparison before integration to prevent incomparable results from entering the batch, accepting a separate verification cost."
proposal: SPEC-adaptive-parallel-exploration
status: accepted
created_at: 2026-12-18
---

# [ADR-adaptive-trial-selection] Compare adaptive trials before integration

Superseded in part by `ADR-leads-on-request`: the clause "The Host coordinates bounded trials directly because local follow-ups fit the assigned scope" for leads the user asks for only.

## 1. Context & Problem Statement

Several writers can improve a build independently. A trial can look fastest by skipping a required
test. Batch review examines the combined result after selection, when the other candidates may already
have been dropped.

## 2. Decision Drivers

- Compare equivalent outputs before spending the remaining budget on integration.
- Keep local choices moving while preserving one owner for resource and recovery decisions.
- Retain independent verification when parallel capacity falls.

## 3. Considered Options

- **Existing assignments alone** minimize setup but leave workload differences unresolved.
- **Direct bounded trials with independent reproduction** (selected) spend verification effort only
  on a consequential choice and keep one recovery path.
- **One lead per trial** can distribute follow-up decisions but requires new authority and another
  ownership transfer at recovery.

## 4. Decision Outcome

- The Host coordinates bounded trials directly because local follow-ups fit the assigned scope.
  → `CAP-DLV-adaptive-development#hub-only-collaboration` (MUST).
- The Host sets common inputs and protects the verification budget.
  → `CAP-DLV-adaptive-development#common-comparison` (MUST).
- Independent reproduction precedes selection so an incomplete workload cannot win on speed.
  → `CAP-DLV-adaptive-development#independent-comparison` (MUST).
- If no candidate qualifies, the last verified result stands.
  → `CAP-DLV-adaptive-development#selection-fallback` (MUST).

## 5. Consequences

Bounded assignments reduce repeated dispatch for predictable choices. Reproduction costs extra effort,
and unavailable independent evidence can leave the goal unmet. Reconsider leads if real traces show
that local decision queues persist and removing them yields another decisive check or a verified result
within the same limit while retaining recovery and independent review.

## 6. Confirmation

Review the trial returns and combined diff against `UC-advance-an-idea`. Check a missing required
test, a hybrid candidate and recovery of an interrupted writer. Distinguish executed evidence from
simulated outcomes.
