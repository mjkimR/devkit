---
id: ADR-trivial-triage-fixes
title: Fix trivial suggestions during review triage
summary: "For P3 findings in review triage, we fix those whose edit is a few harmless lines and leave the rest to the caller, to save a second request, accepting edits that only local checks verify."
proposal: SPEC-fix-trivial-triage-findings
status: accepted
created_at: 2026-12-22
supersedes: [ADR-review-triage-loop]
---

# [ADR-trivial-triage-fixes] Fix trivial suggestions during review triage

## 1. Context & Problem Statement

Triage leaves every P3 finding to the caller so that optional work does not grow a review.
For a fix of a few harmless lines, asking for it costs the caller more than the edit.

## 2. Decision Drivers

- Spend no caller decision on an edit that cannot change behavior.
- Keep optional work from growing the change or adding review rounds.
- Keep one grading rubric.

## 3. Considered Options

- **Leave every P3 to the caller** keeps the change smallest but needs a second request for each trivial fix.
- **Fix trivial P3 findings under stated conditions** (selected) removes that request. The agent judges whether an edit is
  trivial.
- **Fix every P3** needs no judgment but lets optional work grow the change.

## 4. Decision Outcome

Fix a P3 only where the caller has nothing to decide.

Supersedes in part `ADR-review-triage-loop`: P3 remains optional and appears once if still applicable, and a first pass with P1 and repairs triggers one follow-up.

- A confirmed P3 is fixed after P1 and P2 when the edit takes a few lines inside the target and alters no behavior, public
  name, contract, documented rule or test expectation. → `CAP-DIST-essential-bundle#triage-fixes` (MUST)
- A P3 fix that makes a check fail or cannot be verified is reverted. → `CAP-DIST-essential-bundle#triage-fixes` (MUST)
- Every other P3 appears once as a suggestion. → `CAP-DIST-essential-bundle#remaining-suggestions` (MUST)
- Only P1 and P2 fixes after a verified P1 lead to a follow-up. → `CAP-DIST-essential-bundle#bounded-review-rework` (MUST)
- The grades keep their evidence thresholds, so reviewers and callers read them as before.

## 5. Consequences

- **Positive**: The caller decides only on suggestions with a real choice.
- **Negative / Risks**: In a pass without a P1, no second review checks the P3 edit. The conditions and the revert limit
  the damage.
- **Follow-ups**: If P3 edits turn out to change behavior, return to leaving every P3 to the caller.

## 6. Confirmation

`bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py` checks the instructions. Review
only: whether an edit is trivial.
