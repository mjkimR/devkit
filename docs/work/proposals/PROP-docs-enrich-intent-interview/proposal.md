---
id: PROP-docs-enrich-intent-interview
title: Ask about recurring choices during document enrichment
summary: "Help people explain consequential choices that clear behavior leaves open while keeping the interview short and optional."
status: reviewing                         # draft | reviewing | accepted
created_at: 2026-12-31
target_area: behavior/capabilities/distribution/
priority: high                        # critical | high | medium | low
size: M                               # advisory estimate, gates nothing: S | M | L | XL (dependent waves)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    - bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/
    - bundles/devkit-essential/tests/integration/bundles/essential/
    - bundles/devkit-essential/README.md
    - guides/install/bundle-recommendations.md
  excludes:
    - docs/direction/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-docs-enrich-intent-interview] Ask about recurring choices during document enrichment

**Purpose.** Maintainers using `kit-docs-enrich` should be able to explain which human choices should guide future
work even when the current behavior is clear. The skill should ask only about consequential gaps and make them easy
to answer or skip. A review that leaves those choices hidden or asks people to reconstruct every detail misses the goal.

## 1. Background & Hypothesis

`CAP-DIST-essential-bundle` rules from `CAP-DIST-essential-bundle#documentation-review-entry` through
`CAP-DIST-essential-bundle#empty-documentation-review` cover focused review, evidence, open questions and edit authority.
The Intent check traces an existing choice and rejects behavior alone as proof
(`bundles/devkit-essential/src/devkit_essential/bundles/essential/bundle/skills/kit-docs-enrich/SKILL.md:55-59`).
A maintainer can still know exactly what an import does without knowing which trade-off should survive a redesign.
For example, rejecting an entire file on one invalid row could protect consistency at the cost of extra retries.
Only the person responsible can confirm whether that cost is acceptable for future imports.

## 2. Technical Spike Questions

Which open choice merits the next turn? Use the existing ranking and stop conditions below.
The current skill already separates questions from fixes. The missing step is recognizing a choice even
when the implementation has no defect.

## 3. Proposed Design & Impact

Within the selected focus, check the relevant sources and prior decisions before asking about Intent.
Ask proactively when a recurring choice could change future work and the evidence leaves it open.
Skip settled choices and low-impact details. Borrow the interview approach from Adaptive discovery while keeping
the skill usable on its own.

Start with the situation and what is at stake. Give a reasoned recommendation and explain each option's impact
and who bears its cost. Allow a free answer or a skip for one item, a topic or the entire interview.
Use the answer to narrow any follow-up. Leave skipped or unanswered choices open.

Separate a person's explicit answer for later cases from authorization to edit.
Preserve the existing review and verification steps. Align the skill, capability, user guidance and tests.

## Non-Goals

Exclude automatic invocation, changes to Adaptive discovery, new runtime dependencies and changes to Knowledge curation.

## 4. Lifecycle & Retirement Criteria

Deliver the capability additions in the blueprint alongside the standalone skill, package README,
installation recommendations and focused integration checks in `test_explicit_skills.py`.
Check the published instructions mechanically and walk the scenarios below against the actual wording.
Record the turns, alternatives and file effects. Distinguish inspection from a live agent run.

## Planning decisions

The user chose a short, optional interview for this skill. Use the smallest distinguishing question
from Adaptive discovery (Product clarification, steps 2–4) inside the existing review.
A generic invitation to add context leaves the maintainer to discover the trade-off.
A separate questionnaire would repeat discovery and make skipped topics harder to track.
Keep the ranking and omission report in §4 of the skill. Count an interviewed problem once in the same
five groups, even when it also has a fix. Start with a broad priority that can eliminate narrower questions.
Count follow-ups toward the first round. Offer more only when worthwhile and wait for interest before another round.

For example, if retries are frequent and rows are independent, ask whether future imports should
save valid rows or reject the file together. Saving valid rows reduces repeat work for uploaders
but requires operators to identify failures. Rejecting the file preserves a single outcome but makes
uploaders retry everything. Recommend saving valid rows on those facts. Leave room for another policy
or a skip. Drop questions about partial success if the maintainer requires atomic imports.

## Acceptance Criteria

Read the user decisions in Planning decisions and the blueprint alongside the following sources before editing.

- [AC-01] A maintainer explicitly requests Intent for imports with only a supplied guide and tests showing
  rejection. Without devkit, Adaptive or edit rights, explain the verified scope and ask about future priorities
  as above. Confirm neither installation nor writes. Keep unclear focus to the existing one-line choice.
  See `global/intent/essential-skill-invocation` Priority and `CAP-DIST-essential-bundle#documentation-review-entry`.
- [AC-02] Repeat with an applicable answer, then a partial replacement. Preserve covered cases and ask only
  about material gaps. Verify no prompt for cosmetic details or Knowledge-only review. An inaccessible
  decision source stays unchecked. Show where to obtain the missing passage and hold dependent conclusions.
  See `global/intent/docs-intents` Priority and `global/intent/docs-knowledge` Priority.
- [AC-03] With five fixes and several unrelated consequential choices, reserve decision space, disclose
  omissions and ask one question at a time. Verify the short first round, reasons, affected parties,
  free answer, unsupported recommendation case and pruning after each reply against the blueprint.
  See `CAP-DIST-essential-bundle#useful-changes`. Wording stays flexible.
- [AC-04] Replay item, topic and whole interview skips. Respect each scope through the review, continue
  independent work and keep unanswered choices open. With a partial free answer, silence, a one-off
  exception or delegated discretion, propose only explicit terms for future cases. Leave unstated costs
  unknown. See `global/intent/recurring-decisions` Priority and `CAP-DIST-essential-bundle#human-choices`.
- [AC-05] An answer alone leaves files untouched absent separate authority. Check that “apply all”
  still selects only displayed fixes. Recheck an independently authorized edit after a source changes,
  retain proposal challenge, hold stale claims and verify the reader lookup for any delivered fix.
  See `CAP-DIST-essential-bundle#edit-authority` and `CAP-DIST-essential-bundle#evidence-refresh`.
