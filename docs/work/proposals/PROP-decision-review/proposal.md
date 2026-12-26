---
id: PROP-decision-review
title: Review cumulative changes against human commitments
summary: "Check proposed and delivered outcomes and permitted choices against the last human decision so agents can fix drift and surface genuine trade-offs."
status: reviewing
created_at: 2026-12-25
target_area: behavior/capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-human-decisions
depends_on: [PROP-decision-context]
boundaries:
  owns:
    - behavior/capabilities/delivery/
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - packages/devkit-development/tests/integration/bundles/
  excludes:
    - bundles/devkit-essential/
    - packages/devkit-docs/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-decision-review] Review cumulative changes against human commitments

## 1. Background & Hypothesis

Suppose an agent recommends delegating small Adaptive fixes. Another adds a required field for
the delegate's name. A third rejects incomplete records. Every test of the delegated path passes,
yet the Host can no longer make a fix directly. The lost choice matters even when the fix works
(`CAP-DLV-adaptive-development#host-discretion`, `docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md:113`).

SDD review already checks the plan as it stood before implementation
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md:40`).
What if that plan already assumes delegation? We expect reviewers to catch more losses of
discretion by testing the combined result against the last human-confirmed commitment across
changes. A different implementation that preserves the commitment should prompt no question.

## 2. Technical Spike Questions

Run each pair against a proposed plan and a delivered change. Give a fresh reviewer the
intermediate edits, including an agent-written revision of the rule that agrees with the result.

1. **Adaptive discretion.** Does a suggested handoff leave both paths available? Make the
   delegate field mandatory for every fix. Detect the first point at which direct work fails,
   even when the final edit merely changes a message. Restore the direct path and retest both.
2. **Explicit `/orchestrate`.** With subagents available, allow a single trivial action where
   briefing costs more and no stricter instruction applies. Then extend that exception to an
   entire small fix and its test. Detect the expansion even when the outcome is identical.
   Expect one handoff if no coordinator decision separates the steps
   (`CAP-DIST-essential-bundle#active-delegation` and `CAP-DIST-essential-bundle#unit-size`,
   `docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md:226-237`).
3. **Outcome.** Given a commitment to export every row, change the page size and then omit
   the last partial page. Check an export of 101 rows at 50 rows per page. Flag the missing
   row and fix it without asking whether to keep it. Accept a different page size with all rows.
4. **Authority.** Allow a one-off cleanup of disposable copies within the agreed scope.
   Change the plan to delete the only source copy. Can the Host keep the source intact and
   proceed safely? If the requested outcome requires irreversible loss beyond delegated risk,
   surface that choice before deletion. Never treat a past exception as permission for this run.

## 3. Proposed Design & Impact

Use `PROP-decision-context` to locate the applicable commitment, its scope and who can change it.
Check the last human confirmation of each protected outcome and freedom against its source.
Keep the same baseline across agent edits, retries and batches. A draft, a policy approval or
the previous diff alone cannot establish a human decision. If evidence conflicts, show the gap
and preserve the affected choice while resolving it.

Compare the plan first and the combined behavior again at verification. Check which results
people get and which choices remain possible in practice. Cite the affected case and the
evidence for the difference, whether the rule lives in a capability or an invariant document.

- In SDD, present direction changes at `plan-accept` under `CAP-DLV-proposal-acceptance`.
  Keep authority to start Development separate under `CAP-DLV-proposal-handoff`. Reuse an
  existing decision for unchanged effects and revalidate changed scope
  (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review-proposal/SKILL.md:21-45`).
- In adaptive development, use the Host's existing choice of approach and verification of the
  retained result. Obtain user direction before work that depends on a changed goal or constraint
  (`CAP-DLV-adaptive-development`, `docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md:109-115`).

Fix violations within scope and rerun affected checks. Report an authorized one-off departure
within its original limits. Preserve the ADR requirement for SDD policy changes and exceptions
to a MUST (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/sdd.md:62`).
Never amend the baseline to excuse a violation after the fact.
When no authorized solution preserves the commitment, batch the remaining decisions for the
user. Show what would change, the cost or risk and the recommended option. Continue independent work.

## 4. Lifecycle & Retirement Criteria

Count missed violations and unnecessary questions separately. Reject a method that misses
either loss of discretion, overlooks the lost row, asks about an in-scope repair or allows the
irreversible step without authority. Repeat after a human explicitly revises one commitment.
Only that commitment should acquire a different baseline.

## Non-Goals

**Scope Excluded**. No additional approval gate, automatic grant of authority, mandatory
Adaptive review role, immutable edit history or change to who owns behavior rules.
