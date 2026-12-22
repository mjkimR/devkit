---
id: ADR-review-triage-loop
title: Explicit code review and bounded fixes
summary: "For delegated implementation, we start code review and fixes through explicit triage to let callers choose the review point, accepting that a triage invocation can edit the working tree."
proposal: SPEC-review-triage-loop
status: accepted
created_at: 2026-12-22
supersedes: [ADR-essential-review-p3]
---

# [ADR-review-triage-loop] Explicit code review and bounded fixes

Superseded in part by `ADR-trivial-triage-fixes`: P3 remains optional and appears once if still applicable, and a first pass with P1 and repairs triggers one follow-up.

## 1. Context & Problem Statement

A developer may delegate several edits before the combined change is ready for review.
Starting a review after each implementation interrupts that work. Separate grading instructions can diverge.

## 2. Decision Drivers

- Let the caller choose when fixes begin.
- Keep one grading rubric and preserve evidence for optional suggestions.
- Bound the cost of checking fixes.

## 3. Considered Options

- Automatic review after implementation gives early feedback but interrupts intermediate edits.
- Explicit reporting alone preserves a read-only default but needs a second request for repairs.
- Explicit review and fixes (selected) keeps timing under caller control and requires a clear write boundary.

## 4. Decision Outcome

Give `review-triage` the review procedure so callers can coordinate work independently.

Supersedes in part `ADR-essential-review-p3`: Review ownership and delivery of suggestions move from the orchestrator to explicit triage.

- Orchestration alone ends implementation with check results. → `CAP-DIST-essential-bundle#review-timing` (MUST).
- Explicit triage fixes confirmed P1 and P2 within scope unless limited to a report. →
  `CAP-DIST-essential-bundle#triage-fixes` (MUST).
- P3 remains optional and appears once if still applicable. → `CAP-DIST-essential-bundle#remaining-suggestions` (MUST).
- A first pass with P1 and repairs triggers one follow-up. → `CAP-DIST-essential-bundle#bounded-review-rework` (MUST).
- A pass without P1 ends after any repairs and checks. → `CAP-DIST-essential-bundle#triage-stop` (MUST).

## 5. Consequences

Callers who want findings alone must request a report only. A P2-only fix receives local verification.
A second pass can leave unresolved issues for the caller.

## 6. Confirmation

Run the orchestration and explicit skill tests under `bundles/devkit-essential/tests/integration/bundles/essential/`.
Check the P2-only and mixed examples against both routes.
