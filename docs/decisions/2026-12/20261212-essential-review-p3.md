---
id: ADR-essential-review-p3
title: Optional findings in essential review and triage
summary: "For essential code review and triage, we show evidence-backed P3 suggestions without extending rework, to preserve caller choice, accepting one more count and a short optional section."
proposal: SPEC-essential-review-p3
status: accepted
created_at: 2026-12-12
---

# [ADR-essential-review-p3] Optional findings in essential review and triage

Superseded in part by `ADR-review-triage-loop`: Review ownership and delivery of suggestions move from the orchestrator to explicit triage.

## 1. Context & Problem Statement

A small local ambiguity can have an obvious fix but no maintenance payoff large enough for P2.
Callers lose the chance to act if either the reviewer or explicit triage drops it.
Treating every preference as actionable would swamp the report.

## 2. Decision Drivers

- Keep useful, evidenced suggestions visible to the caller across review and triage.
- Keep taste, speculative defenses and unrelated work out of review.
- Bound rework by defects and preserve independent, self-contained skills.

## 3. Considered Options

- Keep two grades. This keeps reports short but hides actionable suggestions.
- Extend the reviewer alone. This saves one skill edit but still loses suggestions at triage.
- Extend both skills (selected). This requires matching examples in two sets of asset checks.

## 4. Decision Outcome

Use the same evidence threshold in both skills so a concrete suggestion can survive explicit triage.

- Reviewers distinguish optional improvements from unsupported preferences. →
  `CAP-DIST-essential-bundle#optional-review-evidence` (MUST).
- The orchestrator leaves suggestions with the caller when P1 rework ends. →
  `CAP-DIST-essential-bundle#remaining-suggestions` (MUST).
- Explicit triage reports optional findings. →
  `CAP-DIST-essential-bundle#review-triage` (MUST).
- Triage limits follow-up to prior findings and fix-introduced P1 regressions. →
  `CAP-DIST-essential-bundle#triage-follow-up` (MUST).

## 5. Consequences

Callers can skip P3 without another review. Both count lines grow. The two independently deployed texts
can diverge when one changes, so a change to either rubric calls for checking both against the same examples.

## 6. Confirmation

Check `test_orchestrate_skill.py` and `test_explicit_skills.py` under
`bundles/devkit-essential/tests/integration/bundles/essential/`. Review the P3-only and mixed re-review examples
against each reporting path.
