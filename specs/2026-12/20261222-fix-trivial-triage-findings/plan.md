---
id: PLAN-fix-trivial-triage-findings
spec: SPEC-fix-trivial-triage-findings
---

# Technical Plan: `SPEC-fix-trivial-triage-findings` Fix trivial findings during review triage

## 1. Constitution & Invariant Review

`ADR-review-triage-loop` keeps P3 findings unapplied and lets any repair after a P1 lead to a follow-up. A new ADR,
`ADR-trivial-triage-fixes`, replaces these two clauses and keeps the others.

## 2. Architecture Overview & Impact

Guidance only: the `review-triage` skill in `devkit-essential`, with the rules **Bounded review rework**, **Remaining
suggestions**, **Triage fixes** and **Triage stop** of `CAP-DIST-essential-bundle`, the package README and the bundle
recommendations.

## 3. Component & Interface Design

Step 4 of the skill states the conditions. Step 5 bases the follow-up on P1 and P2 fixes only. The grading rubric and the
verbatim reviewer rules stay as they are, so reviewers do not learn which findings get fixed.

## 4. Storage & State Management

None.

## 5. Error Handling & Edge Cases

A P3 fix that makes a check fail is reverted and listed as a suggestion. With a blocked P1 and only P3 fixes there is
nothing to re-review, so no second round starts.

## 6. Verification & Test Plan

`test_explicit_skills.py` states the conditions, the revert and the stop. Then lint, types, `uv run devkit rules check`
and `just test-affected`. Effort `medium`, because the change alters an accepted decision.
