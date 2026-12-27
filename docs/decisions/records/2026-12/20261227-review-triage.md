---
id: ADR-review-triage
title: "Leave review timing to the caller and bound repairs"
summary: "For delegated edits, we start review on explicit triage and fix only trivial P3s alongside confirmed defects to save caller attention, accepting that a small edit may get no second review."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-essential-review-p3
  - ADR-review-triage-loop
  - ADR-trivial-triage-fixes
---

# [ADR-review-triage] Leave review timing to the caller and bound repairs

## 1. Context & Problem Statement

Reviewing every intermediate edit interrupts delegated work. A two-grade report loses useful suggestions, yet
asking about every minor correction puts work back on the caller. Review and triage ship independently.

## 2. Decision Drivers

- Keep useful, evidenced suggestions visible to the caller across review and triage.
- Keep taste, speculative defenses and unrelated work out of review.
- Bound rework by defects and preserve independent, self-contained skills.

- Let the caller choose when fixes begin.
- Keep one grading rubric and preserve evidence for optional suggestions.
- Bound the cost of checking fixes.

- Spend no caller decision on an edit that cannot change behavior.
- Keep optional work from growing the change or adding review rounds.
- Keep one grading rubric.

## 3. Considered Options

### Optional findings in essential review and triage (ADR-essential-review-p3)

- Keep two grades. This keeps reports short but hides actionable suggestions.
- Extend the reviewer alone. This saves one skill edit but still loses suggestions at triage.
- Extend both skills (selected). This requires matching examples in two sets of asset checks.

### Explicit code review and bounded fixes (ADR-review-triage-loop)

- Automatic review after implementation gives early feedback but interrupts intermediate edits.
- Explicit reporting alone preserves a read-only default but needs a second request for repairs.
- Explicit review and fixes (selected) keeps timing under caller control and requires a clear write boundary.

### Fix trivial suggestions during review triage (ADR-trivial-triage-fixes)

- **Leave every P3 to the caller** keeps the change smallest but needs a second request for each trivial fix.
- **Fix trivial P3 findings under stated conditions** (selected) removes that request. The agent judges whether
  an edit is
  trivial.
- **Fix every P3** needs no judgment but lets optional work grow the change.

## 4. Decision Outcome

### Evidence for suggestions

- Use the same evidence threshold in both skills so a concrete suggestion can survive explicit triage.
  (ADR-essential-review-p3)
- Explicit triage grades suggestions under `CAP-DIST-essential-bundle#review-triage`. Reviewers distinguish
  optional improvements from unsupported preferences. (ADR-essential-review-p3) →
  `CAP-DIST-essential-bundle#optional-review-evidence`
- Triage limits follow-up to prior findings and fix-introduced P1 regressions. (ADR-essential-review-p3) →
  `CAP-DIST-essential-bundle#triage-follow-up`

### When to review

- Give `review-triage` the review procedure so callers can coordinate work independently. (ADR-review-triage-loop)
- Orchestration alone ends implementation with check results. (ADR-review-triage-loop) →
  `CAP-DIST-essential-bundle#review-timing`
- Explicit triage fixes confirmed P1 and P2 within scope unless limited to a report. (ADR-review-triage-loop) →
  `CAP-DIST-essential-bundle#triage-fixes`
- A pass without P1 ends after any repairs and checks. (ADR-review-triage-loop) →
  `CAP-DIST-essential-bundle#triage-stop`

### Repairs and follow-up

- Fix a P3 only where the caller has nothing to decide. (ADR-trivial-triage-fixes)
- A confirmed P3 is fixed after P1 and P2 when the edit takes a few lines inside the target and alters no
  behavior, public name, contract, documented rule or test expectation. (ADR-trivial-triage-fixes) →
  `CAP-DIST-essential-bundle#triage-fixes`
- A P3 fix that makes a check fail or cannot be verified is reverted. (ADR-trivial-triage-fixes) →
  `CAP-DIST-essential-bundle#triage-fixes`
- Every other P3 appears once as a suggestion. (ADR-trivial-triage-fixes) →
  `CAP-DIST-essential-bundle#remaining-suggestions`
- Only P1 and P2 fixes after a verified P1 lead to a follow-up. (ADR-trivial-triage-fixes) →
  `CAP-DIST-essential-bundle#bounded-review-rework`
- The grades keep their evidence thresholds, so reviewers and callers read them as before. (ADR-trivial-triage-fixes)

## 5. Consequences

Optional suggestions can be declined without another review. The two count lines grow and the separately
deployed rubrics can drift. Check both against the same examples when either changes.

Callers who want findings alone must request a report only. A P2-only fix receives local verification.
A second pass can leave unresolved issues for the caller.

- **Positive**: The caller decides only on suggestions with a real choice.
- **Negative / Risks**: In a pass without a P1, no second review checks the P3 edit. The conditions and the
  revert limit
  the damage.
- **Follow-ups**: If P3 edits turn out to change behavior, return to leaving every P3 to the caller.

## 6. Confirmation

Check `test_orchestrate_skill.py` and `test_explicit_skills.py` under
`bundles/devkit-essential/tests/integration/bundles/essential/`. Review the P3-only and mixed re-review examples
against each reporting path.
`bundles/devkit-essential/tests/integration/bundles/essential/test_explicit_skills.py` checks the instructions. Review
only: whether an edit is trivial.
