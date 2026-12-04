---
id: PROP-review-verified-rules-target
title: Review-verified rule status target blueprint
summary: "Plans the Living Spec changes that add a bare [review] rule marker, a computed review status ranked below implemented, its reporting and selection in devkit docs evidence and show, its hygiene notice, the reconcile check that uses it, and the per-rule backfill of the rules review verifies."
status: draft
proposal: PROP-review-verified-rules
created_at: 2026-12-04
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
---

# [PROP-review-verified-rules-target] Review-verified rule status target blueprint

This is the future contract for `PROP-review-verified-rules`. The planned rules are written:
`CAP-DOCS-document-model` section 3.6 rule 11, `CAP-DOCS-contract-evidence` section 3.4 rules 4-7,
`CAP-GOV-spec-rules` section 3.18 rule 5 and `CAP-DLV-delivery-workflows` section 3 rule 18. The rest below is the
non-rule change and the backfill Development makes.

## Before and after

| Need | Before | After |
| --- | --- | --- |
| A rule verified by review or judgment | `unverified`, like a rule missing a test | `review` from a bare `[review]` marker |
| Rules that lack a test they should have | Mixed into 176 `unverified` rules at the Planning head | `devkit docs evidence --status unverified` lists only them |
| A `review`-marked rule that gains a counted test | n/a | `implemented`, with the notice `RULE_REVIEW_TESTED` asking to drop the marker |
| A delivered rule left without a test at reconcile | Test or a `reconcile.md` statement | Test, `[review]` when it meets the criterion, or a statement |

## `CAP-DOCS-document-model`

- When rule 11 lands: fold it into **Rule markers** (three keywords; the `review` meaning and its criterion),
  **Marker lookalikes** (an argument on `partial` or `review`) and **Marker record** (`marker` gains `review`), then
  delete rule 11. The rule IDs `rule-markers`, `marker-lookalikes` and `marker-record` stay.
- Section 2 In-Scope and the frontmatter `summary` name the `review` marker beside `planned` and `partial`. The parse
  memo needs no format version change: its fingerprint covers the parse module source (section 3.4 rule 3).

## `CAP-DOCS-contract-evidence`

- When the planned rules land: delete **Computed status**, rename **Computed status with review** to it at position 1
  (rule ID `computed-status` stays) and renumber rules 5-7 to 2-4 after it (**Status is data** moves to 5); update the
  numbered citations of these rules, the 4.7 row of `RULE_REVIEW_TESTED` included. Status counts tests of every
  evidence source through 3.2 rule 3 whichever of this proposal and `PROP-frontend-contract-evidence` lands first;
  neither rule text cites the other proposal. Rule 3.5 rule 3 needs no change: without a collection
  only `planned` and `partial` give a status (`PROP-frontend-contract-evidence` replaces that rule for its evidence
  sources; its wording "the status its `planned` or `partial` marker gives and none otherwise" already holds).
- Frontmatter `summary`, section 1 and section 2 In-Scope: the `review` status and `--status`.
- Section 4.2: `devkit docs evidence` gains `[--status STATUS]...`. Section 4.3: `marker=planned|partial|review|-`
  and `review=<n>` after `partial=`; "the five status counts add up to `rules`". Section 4.4: `marker=` likewise.
  Section 4.5: `statuses` gains `"review"`. Section 4.6: `RULE_REVIEW_TESTED` never changes the exit. Section 4.7:
  add `RULE_REVIEW_TESTED` (`NOTICE`, `devkit_docs.features.evidence.models.errors.RuleReviewTestedNotice`): a
  `review`-marked rule computed `implemented` (3.4 rule 5); `[TARGET]` is `<path>:<line>`, `[FIX]` removes the
  marker. Extend the `ARGUMENT_INVALID` row with an unknown `--status` value.
- Section 5: add a third rule `Third` marked `[review]` with no test to the example, `status=review marker=review`,
  and `review=1` in the summary.

## `CAP-GOV-spec-rules`

- When rule 5 lands: add `SPEC_REVIEW_MALFORMED` to the list of rule 2 and delete rule 5; the section 3.18 lead says
  planned, partial and review markers.

## `CAP-DLV-delivery-workflows`

- When rule 18 lands: replace the two `devkit docs evidence` sentences of rule 15 with rule 18's text and delete rule
  18.

## Bundle assets and package documents (no rule IDs)

- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md`: one line on
  `[review]` with its criterion (guidance or judgment no assertion can check; never on a rule a command, exit code,
  file or index makes observable).
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/capability.md`: the rule-name comment names
  `**Name**: [review]`.
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md` and
  `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md`: the
  `--uncovered` run over the delivered rule IDs, `review` accepted as satisfied, the three outcomes of
  `CAP-DLV-delivery-workflows` rule 18, and the P2 for a `[review]` marker the criterion excludes. `PROP-frontend-contract-evidence` also edits `reconcile-reviewer.md`
  (its evidence-source failure); the Host serializes the two.
- `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md`: read a
  `[review]` rule as verified by review, its absence of tests no coverage gap; a rule with no counted test and no
  marker stays a coverage gap.
- `packages/devkit-docs/README.md`: the status module names the `review` status.
- ADR pointers: handoff promotes `PADR-review-rule-status` and writes the reciprocal "Superseded in part by" lines
  into `ADR-computed-rule-status` and `ADR-rule-markers` from its statements; Development does not edit
  `docs/decisions/`.

## Backfill

Development applies the marker to the rules `materials/backfill-inventory.md` lists (149 non-viewer `unverified`
rules at the Planning head), re-derived at its own head with `devkit docs evidence --uncovered -n 0 --format json` (status `unverified`) before
any marker is added, excluding `CAP-VIEW-repository-viewer`. The marker feature lands before the backfill.

- **Per-rule judgment**: each rule gets exactly one outcome, recorded in a table in the spec bundle's `materials/`
  (rule ID, outcome, one-line reason naming what verifies it or the deterministic test that could):
  - `review`: checking the rule needs an agent or a human to act or judge (`CAP-DOCS-document-model` section 3.6
    rule 11); the marker is added as
    `N. **Name**: [review] <rule text>`, keeping the rule text otherwise unchanged.
  - `test-missing`: a deterministic test of devkit code, a command's output, an exit code or the structure of an index
    or shipped file can check some part of it without running an agent; it stays unmarked and `unverified`. The
    backfill writes no new test.
  - `prose` (only if the user chooses q3 option b; the recommendation has no such outcome): the item states no
    obligation, `devkit docs refs <rule ID>` is empty and an `rg` sweep of the rule ID finds no citation; it becomes
    an unnumbered bullet or paragraph.
- **Judged by**: the criterion text, not by the subagent classification counts in the proposal background. A rule
  that mixes a guidance obligation with a testable part is `test-missing`, even when its text names review as its
  verifier (for example `CAP-GOV-rule-authoring#file-local-extraction`); the presence or wording of guidance text in a
  bundle asset never counts as a testable part. An agent-produced artifact (a report, a measurement record) is not
  a shipped file: a rule that only obliges an agent to write it is `review`.
- **Verified by**: after the backfill, `devkit docs evidence --status unverified -n 0 --format json` lists exactly
  the `test-missing` rules of the table plus the `CAP-VIEW-repository-viewer` rules still unverified at that head,
  `--status review` lists exactly the `review` rules, and `reconcile-reviewer` checks every added marker under
  `CAP-DLV-delivery-workflows` rule 18.
