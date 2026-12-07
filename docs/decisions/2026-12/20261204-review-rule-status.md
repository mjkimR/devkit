---
id: ADR-review-rule-status
title: Review rule status from an in-text marker
summary: For capability rules verified by review or judgment rather than a test, we add a bare [review] rule marker that yields a computed review status ranked below implemented, to make unverified mean only a missing test, accepting a third marker keyword and a judgment criterion applied per rule.
proposal: SPEC-review-verified-rules
supersedes: [ADR-computed-rule-status, ADR-rule-markers]
status: superseded
superseded_by: ADR-opt-in-contract-links
created_at: 2026-12-04
---

# [ADR-review-rule-status] Review rule status from an in-text marker

Superseded by `ADR-opt-in-contract-links`: Decision Outcome clauses 1 to 4, every decision it holds (marker,
criterion, status and reports), replaced by its clauses 1, 2, 4, 5 and 6.

Superseded in part by `ADR-living-spec-lifecycle-status`: clause 3, the inputs of a rule's status; a rule of a `planned` capability is `planned` before its marker and tests are read.

## 1. Context & Problem Statement

`ADR-computed-rule-status` computes a rule's status as `planned`, `partial`, `implemented` or `unverified`, and
`ADR-rule-markers` admits only the `planned` and `partial` markers: status is never hand-written. At the Planning
head 176 of 716 rules are `unverified`, and most of the 149 outside `CAP-VIEW-repository-viewer` (which
`SPEC-frontend-contract-evidence` handles) state agent guidance carried by bundle assets or judgments a reviewer
makes (`docs/materials/2026-12/20261204-review-verified-rules/backfill-inventory.md`). A keyword assertion on an asset would count as a test yet verify no
meaning, so these rules stay `unverified` beside rules that lack a test they should have, and the count says nothing
actionable. The user agreed to revisit the original decision for this case: a short in-text marker yields a computed
`review` status.

## 2. Decision Drivers

- `unverified` must mean exactly "a test is missing", so its count and list are a work queue.
- Status stays computed on every call from the text and one collection; nothing is stored.
- A deterministic test, when one exists, outranks a claim of review.
- Marker problems never block (`ADR-rule-markers` decision 8); notices never change the exit
  (`ARCH-08-1-agent-output`).
- One way to write each fact: the marker states the verification method, the rule text states the rule.

## 3. Considered Options

Marker form: (a) a bare `[review]`; (b) `[review: guidance|judgment]` carrying a reason kind; (c) `[review: <text>]`
with a free reason. The kind in (b) changes no command's behavior or next step, and the rule text already shows
whether it is guidance or a judgment; (c) adds unparsed prose to the title line.

Precedence of a counted test over `review`: (a) `implemented` wins, with a notice to drop the stale marker; (b) the
marker wins like `partial`, counts beside; (c) a hygiene notice only. Under (b) a rule a test verifies would still read
`review`; (c) needs a collection inside hygiene, which runs no pytest.

Interaction with `planned` and `partial`: one marker per rule stays (`ADR-rule-markers` decision 1). A planned rule
that will be review-verified takes `[review]` when its Development removes `[planned: <ID>]`; a `partial` rule keeps
`partial`.

## 4. Decision Outcome

Chosen (user): form (a), precedence (a), one marker per rule.

1. **Marker**: `review` is the third lower-case marker keyword, read in the positions and with the separators of
   `ADR-rule-markers` decision 1. Its valid form is a bare `[review]`; an argument or a missing `]` is a malformed
   `review` marker (lookalike), which still reads as `review` and raises the hygiene notice `SPEC_REVIEW_MALFORMED`.
   The rule record's `marker` gains the value `review`.
2. **Criterion**: `[review]` marks a rule whose checking needs an agent or a human to act or judge. A rule any part
   of which a deterministic test of devkit code, a command's output, an exit code or the structure of an index or
   shipped file can check without running an agent never carries it, even when its text names review; guidance text
   in a bundle asset never makes a rule testable. `reconcile-reviewer` reports a `[review]` marker a diff adds to such a
   rule (P2).
3. **Status**: a rule's status is `planned`, `partial`, `implemented`, `review` or `unverified`, decided in that
   order; `implemented` counts tests of every evidence source the collection runs. `RULE_REVIEW_TESTED`, a notice of
   `devkit docs evidence` and `devkit docs show`, names a `review`-marked rule computed `implemented`. Without a
   collection a `review`-marked rule shows no status.
4. **Reports**: `marker=review`, `review=<n>` in the summary and `"review"` in the JSON `statuses`; a repeatable
   `--status STATUS` filter on `devkit docs evidence` selects by computed status before paging.

Supersedes in part `ADR-computed-rule-status`: Decision Outcome clause 1, the four status values and their order, and the four status counts of clause 4. Its owner, cache, per-area report and document-status clauses remain in force.

Supersedes in part `ADR-rule-markers`: Decision Outcome clause 1, the two marker keywords; clause 4, the lookalike keywords, which gain `review`; clause 6, the rule record's marker values; and clause 8, the hygiene notice list, which gains `SPEC_REVIEW_MALFORMED`. Its planned, partial, slug and reference clauses remain in force.

## 5. Consequences

- Good: `devkit docs evidence --status unverified` is the list of rules missing a test; `review` counts what review
  carries.
- Good: a test added later wins automatically and the notice cleans up the marker.
- Bad: marking is a judgment per rule; the criterion and the `reconcile-reviewer` P2 are its only checks, and a wrong
  `[review]` hides a missing test until someone reads the rule.
- Bad: the evidence text and JSON gain a status value and a summary key (additive), and the marker grammar a keyword.
- Neutral: no memo format change; the parse memo fingerprint covers the parser source.

## 6. Confirmation

Unit tests of the marker parser (`[review]` in each position, an argument, no closing bracket, a second bracket) and
of the status service (each precedence case, a malformed `review`, `review` with only excluded tests, without a
collection); integration tests of `devkit docs evidence` and `devkit docs show` showing `marker=review`, `review=<n>`,
`--status` selection with paging and `ARGUMENT_INVALID`, and `RULE_REVIEW_TESTED` with exit `0` under `--strict`; a
hygiene extension test for `SPEC_REVIEW_MALFORMED`; the backfill verified as `target-docs.md` Backfill states.
