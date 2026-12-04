---
id: PROP-review-verified-rules
title: Review-verified rule status
summary: Give capability rules verified by review or judgment instead of tests an explicit review status, so unverified means only a missing test.
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-04
target_area: documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - packages/devkit-docs/src/devkit_docs/
    - packages/devkit-docs/tests/
    - packages/devkit-docs/README.md
    - packages/devkit-spec/src/devkit_spec/base/errors.py
    - packages/devkit-spec/src/devkit_spec/features/governance/
    - packages/devkit-spec/tests/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md
    - packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md
    - docs/capabilities/
  excludes:
    - docs/decisions/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-review-verified-rules] Review-verified rule status

## 1. Background & Hypothesis

Rule status is computed (`CAP-DOCS-contract-evidence`): `planned` or `partial` by an in-text marker, else
`implemented` with a counted contract test, else `unverified`. After the evidence backfill, 176 of 716 rules are
`unverified`, and about 150 of them are not missing tests:

- About 93 state agent guidance carried by bundle assets (playbook, skill and instruction MUST lines, for example
  in `CAP-DLV-performance-pass`, `CAP-DLV-review-refactor`, `CAP-DLV-test-management`, `CAP-DLV-deep-research`).
  A keyword assertion on the asset would count but verify no meaning and break on every rewording.
- About 56 are judgment or SHOULD rules whose capability docs already say review or behavioral exercise verifies
  them (for example `CAP-DOCS-documentation-ownership`, `CAP-HARN-command-design`, `CAP-DLV-idea-discovery`).
- The 27 `CAP-VIEW-repository-viewer` rules verified by frontend tests are handled by
  `PROP-frontend-contract-evidence`.

Because both kinds share `unverified`, the count does not say which rules lack a test that should exist.

Hypothesis: a short in-text marker, read like `partial`, gives such rules a computed `review` status, so
`unverified` means only a missing test and its count becomes actionable.

## 2. Technical Spike Questions
<!-- Define key uncertainties and technical questions to answer -->
- **Q1**: Marker name and grammar (for example `[review]`, or one carrying its reason kind such as guidance or
  judgment), and whether a reason is required.
- **Q2**: Conflicts: a `review`-marked rule that also has a counted test, and a `review` marker beside `planned` or
  `partial`; notice, error or precedence?
- **Q3**: Should some judgment rules leave the numbered rules for prose instead of being marked?
- **Q4**: How do `devkit docs evidence`, `docs show`, reconcile and hygiene report and treat `review`?

## 3. Proposed Design & Impact

Recommended direction, pending the question round (q1-q3 of this turn's `worker` envelope); recorded in
`decisions/PADR-review-rule-status.md` and written as planned rules in `CAP-DOCS-document-model` section 3.6 rule 11,
`CAP-DOCS-contract-evidence` section 3.4 rules 4-7, `CAP-GOV-spec-rules` section 3.18 rule 5 and
`CAP-DLV-delivery-workflows` section 3 rule 18; `target-docs.md` lists the non-rule changes and the backfill.
Evidence: `materials/backfill-inventory.md` (149 non-viewer `unverified` rules at the Planning head, re-derived with
`devkit docs evidence --uncovered -n 0 --format json`: 716 rules, 540 implemented, 176 unverified).

### Spike answers

- **Q1** (marker): a bare `[review]`, the third marker keyword, in the positions `planned` and `partial` use; an
  argument or a missing `]` is a malformed `review` marker that still reads as `review` and raises the hygiene
  notice `SPEC_REVIEW_MALFORMED`. No reason kind: it would change no command's behavior, and the rule text already
  shows guidance or judgment. Its criterion: checking the rule needs an agent or a human to act or judge; any part a
  deterministic test of devkit code, a command, an exit code or the structure of an index or shipped file can check
  makes it `test-missing` instead, and guidance text in a bundle asset never counts as such a part.
- **Q2** (conflicts): one marker per rule stays, so `[review]` never sits beside `planned` or `partial`; a planned
  rule that ends review-verified takes `[review]` when Development removes its `[planned: <ID>]`. A counted test
  outranks the marker: the order is `planned`, `partial`, `implemented`, `review`, `unverified`, and the notice
  `RULE_REVIEW_TESTED` (never changing the exit) asks to drop a stale marker. Counted tests include every evidence
  source `PROP-frontend-contract-evidence` plans.
- **Q3** (prose instead of a marker): recommended (q3 option a) that this backfill converts no rule to prose: every rule
  is marked `review` or left `test-missing`, and a rule that states no obligation is rewritten in a separate change.
  Conversion deletes a rule ID, and `devkit docs refs` misses citations in bundle assets and source comments
  (`CAP-DOCS-document-model` section 3.5 rule 7). Under option b, conversion needs no obligation, empty `refs` and an
  `rg` sweep of the rule ID over the repository.
- **Q4** (reporting): `marker=review` and `status=review` in `evidence` and `show`, `review=<n>` in the summary and
  `"review"` in the JSON `statuses`; a repeatable `--status STATUS` filter on `evidence`; without a collection a
  `review` rule shows no status. Hygiene adds `SPEC_REVIEW_MALFORMED`; reconcile keeps
  `devkit docs evidence --uncovered`, now over the delivered rule IDs instead of whole capabilities, accepts status
  `review` as satisfied, and asks a test, a `[review]` meeting the criterion or a stated reason for every other listed
  rule (a delivered `[partial]` rule without a test included), with a P2 for a `[review]` the criterion excludes.

### Design

1. **Grammar and record** (`devkit_docs.features.documents`): the marker parser reads `review` like `partial`
   (bare, malformed on an argument); the rule record's `marker` gains `review`.
2. **Status and reports** (`devkit_docs.features.evidence`): the status service ranks `implemented` above `review`;
   `STATUSES` gains `review`; `evidence` gains `--status`; both commands emit `RULE_REVIEW_TESTED`.
3. **Hygiene** (`devkit_spec.features.governance`): `spec-planned-rules` returns `SPEC_REVIEW_MALFORMED`.
4. **Guidance**: `capability-writing`, the capability template, `spec-sync`, `reconcile-reviewer` and the
   drift-reconciliation playbook name the marker and its criterion.
5. **Backfill**: after the feature lands, Development judges each rule of the re-derived inventory once
   (`review`, `test-missing` or, under Q3 option b, `prose`) against the criterion, records the table in its
   `materials/`, and adds the markers; the backfill writes no test. Verification: `--status unverified` lists exactly
   the `test-missing` rules plus the viewer rules still unverified, and `reconcile-reviewer` checks every added
   marker.

### Planning decisions

- Challenger round 1 (`envelopes/challenger-01.yaml`) folded: one criterion wording in rule 11, rule 18, the PADR
  and the backfill; reconcile selects delivered rule IDs with `--uncovered`; handoff, not Development, writes the
  ADR pointers; retirement numbering fixed and the cross-proposal citation dropped; the PADR's supersession statement
  names `ADR-rule-markers` clauses 4 and 8. Its Decision needed finding 7 is the question round.
- No new feature edge: the change stays inside `devkit_docs.features.documents`, `devkit_docs.features.evidence`
  and `devkit_spec.features.governance`, whose edges exist.
- No parse memo version change: its fingerprint covers the parser source.
- `--status` instead of redefining `--uncovered`: `covered`, `uncovered` and `--uncovered` keep their counted-test
  meaning (`CAP-DOCS-contract-evidence` 3.3 rule 6).
- Concurrency with `PROP-frontend-contract-evidence`: it also writes planned rules into `CAP-DOCS-contract-evidence`
  (3.3 rule 8, 3.5 rule 9, section 3.7) and edits `reconcile-reviewer.md`. This proposal's rules there stay in
  section 3.4; source tests count through 3.2 rule 3 as that proposal's 3.7 rule 3 states, so neither text cites the
  other and either may land first; 3.5 rule 3 needs no change from either.

## 4. Lifecycle & Retirement Criteria

- Retire the planned rules into their owners as `target-docs.md` states when Development lands.
- Retirement of `[review]` itself: a rule loses the marker when a test verifies it (`RULE_REVIEW_TESTED`), or when it
  is rewritten into an observable rule.
