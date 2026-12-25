---
id: ADR-opt-in-contract-links
title: Opt-in contract links with link-presence rule status
summary: For contract evidence that collection can only prove as a link, we report rule status as linked or unlinked, retire the review marker and status, and require no contract link in any delivery role, to cut annotation and audit cost, accepting a breaking rename of status values and filters.
proposal: SPEC-opt-in-contract-evidence
supersedes: [ADR-review-rule-status, ADR-computed-rule-status, ADR-rule-show]
status: accepted
created_at: 2026-12-07
---

# [ADR-opt-in-contract-links] Opt-in contract links with link-presence rule status

Superseded in part by `ADR-paired-development-installation`: the SDD bundle and hygiene provider distribution names only.

## 1. Context & Problem Statement

`ADR-computed-rule-status` and `ADR-review-rule-status` compute a rule's status as `planned`, `partial`,
`implemented`, `review` or `unverified`, and the delivery roles turn that status into obligations: `spec-sync` adds a
`contract` marker test, a `[review]` marker or a written reason for each delivered rule, `reconcile-reviewer` reports
a missing one as P2, and `spec-review` audits every added marker's assertions against the rule text. At the Planning
head 730 rules carry 958 marker decorators and 137 `[review]` markers (`docs/materials/2026-12/20261207-opt-in-contract-evidence/options.md`). Collection proves only
that a counted test names a rule, never that it ran or verifies the rule, so `implemented` overstates the evidence;
once a link is optional, `unverified` no longer names a defect queue. The audits spend review effort on traceability
where it adds little value, and the `drift-reconciliation` playbook reads every rule without a test as a coverage gap
while the delivery roles read the same rule as an action.

## 2. Decision Drivers

- A status token states only what collection proves: a link exists or not.
- Status values do not collide with the raw `covered`/`uncovered` test counts.
- No delivery role, check or playbook requires a link for a rule; a link is the author's choice for a high-value
  invariant.
- Rule addressing (`<CAP ID>#<slug>`), on-demand lookup and the computed, never-stored status stay.
- One way to state each fact: a rule's text states the rule; no marker states how it is verified.

## 3. Considered Options

Status tokens: (a) `linked`/`unlinked` replacing `implemented`/`unverified` (selected); (b) keep
`implemented`/`unverified` and drop only `review`, which keeps the overstating token; (c) accept the old `--status`
values as aliases with a notice, which keeps two spellings of one fact in an agent-facing interface.

Retired `[review]` text: (a) ordinary rule text (selected); (b) a retired-marker lookalike with a hygiene notice, which
keeps a keyword, a code and its tests alive only to announce a removal.

Delivery obligations: (a) none: no evidence run, link, marker or statement is required, and no review finding is
raised for a rule without a counted test (selected); (b) keep the `spec-sync` list as advice without a P2, which keeps
an evidence run in every reconcile that decides nothing.

## 4. Decision Outcome

Chosen: tokens (a), retired text (a), obligations (a), because they state only what collection
proves (first driver) and remove the audits that made links mandatory (third driver).

1. **Status values**: a rule's computed status is `planned`, `partial`, `linked` or `unlinked`, decided in that order:
   `planned` when the rule record's `marker` is `planned` (a lookalike included), otherwise `partial` when it is
   `partial`, otherwise `linked` when at least one collected test of the rule counts in any evidence source, otherwise
   `unlinked`. `linked` records only that a counted test names the rule. Neither `linked` nor `unlinked` is shown
   without a collection of every source. → CAP-DOCS-contract-evidence (planned) rule "Link-presence status" (MUST).
2. **Reports**: `devkit docs evidence` prints `linked=`, `unlinked=`, `planned=` and `partial=` after `uncovered=` in
   `[EVIDENCE_SUMMARY: ...]` and the same four keys in the JSON `statuses`; `devkit docs show` prints the same values
   as `status=`. `covered`, `uncovered` and `--uncovered` keep their counted-test meaning.
3. **Area summary**: `devkit docs evidence` counts the four statuses per capability `area` of the whole selection, in
   text as one `[EVIDENCE_AREA: ...]` line per area before the summary and in JSON as `summary.areas`.
   → `CAP-DOCS-contract-evidence#area-summary` (MUST).
4. **Selection**: `--status` accepts `linked`, `unlinked`, `planned` and `partial`. `implemented`, `unverified` and
   `review` are `ARGUMENT_INVALID` before any collection, the `[FIX]` naming `linked`, `unlinked` or that `review` is
   retired. → CAP-DOCS-contract-evidence (planned) rule "Status selection by link" (MUST).
5. **Review marker retired**: `planned` and `partial` are the only marker keywords; a bracket opening with `review` at
   the marker position is rule text, neither a marker nor a lookalike. The `review` status, the `RULE_REVIEW_TESTED`
   notice, the `devkit-spec` hygiene notice `SPEC_REVIEW_MALFORMED` and every `[review]` marker in the repository's
   capabilities are removed in the same change.
6. **Links are opt-in**: a capability rule needs no `contract` link. `spec-sync` runs no evidence check and requires no
   test, marker or statement for a delivered rule; `reconcile-reviewer` raises no finding for a rule without a counted
   test; `spec-review` keeps no marker-assertion audit, and a marker the diff adds is reviewed as any other test
   change; the maintenance sweep's docs drift area reads a rule without a counted test as neither a mismatch nor a
   coverage gap and uses collected tests as supporting evidence only (`CAP-DLV-maintenance-sweep#docs-drift-without-spec`).
7. **Guidance**: the `docs` and `spec` bundles describe `@pytest.mark.contract` as an optional link from a test to the
   rule it checks, worth adding for a high-value invariant, and no longer teach `[review]`.

Supersedes `ADR-review-rule-status` entirely: its Decision Outcome clauses 1 to 4, every decision it holds (marker,
criterion, status and reports), are replaced by clauses 1, 2, 4, 5 and 6, and it is `status: superseded`.

Supersedes in part `ADR-computed-rule-status`: Decision Outcome clause 1, the status values and their order, and the
status tokens and counts of clause 4. Its owner, cache, per-area report and document-status clauses remain in force.

Supersedes in part `ADR-rule-show`: Decision Outcome clause 2, its last sentence on `implemented` and `unverified`,
now read as `linked` and `unlinked`. Its collection, lookup and degraded-lookup clauses remain in force.

## 5. Consequences

- Good: the status says what collection proves; `unlinked` is data, not a work queue, so adding a link is a choice.
- Good: reconcile and review lose an evidence run, a P2 class and a per-marker audit; the 137 `[review]` markers and
  their per-rule judgment disappear.
- Bad: the rename is breaking for any caller of `--status implemented|unverified|review` and any reader of the JSON
  `statuses` keys; the release carrying it takes a minor bump (`ARCH-07-deployment` §1), chosen by the release
  preparer.
- Bad: no dedicated audit looks for a wrong link any more; ordinary review of the diff and the warnings of
  `ADR-warning-contract-validation` are the only signals.
- Neutral: the parse memo needs no format change; its fingerprint covers the parser source.
- Follow-up: `SPEC-external-evidence-source-scoping` and `SPEC-active-work-cli-overlay` build on these tokens; the
  `[planned]` + `linked` notice belongs to `SPEC-decouple-planned-rule-markers`.

## 6. Confirmation

Unit tests of the status service (each precedence case, a malformed `planned`, a `partial` rule with tests, without a
collection) and of the marker parser (`[review]` at the marker position reads as rule text); integration tests of
`devkit docs evidence` (`linked=`/`unlinked=` counts, `[EVIDENCE_AREA: ...]` lines and `summary.areas`, `--status`
selection with paging, `ARGUMENT_INVALID` for each retired value) and `devkit docs show` (`status=linked`); the hygiene
test without `SPEC_REVIEW_MALFORMED`; guidance tests of `spec-sync`, `reconcile-reviewer`, `spec-review` and
`capability-writing` asserting the removed obligations are absent; after the strip, `devkit docs evidence --format json
-n 0` reports no `review` key and no rule line in `docs/capabilities/` opens its text with `[review]`.
