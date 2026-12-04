---
id: SPEC-review-verified-rules
title: Review-verified rule status
summary: Give capability rules verified by review or judgment instead of tests an explicit review status, so unverified means only a missing test.
status: in-progress
created: 2026-12-04
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-contract-evidence, CAP-GOV-spec-rules, CAP-DLV-delivery-workflows, CAP-DLV-drift-reconciliation]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-review-verified-rules] Review-verified rule status

## 1. Problem Statement & Motivation

Handed off from proposal PROP-review-verified-rules on 2026-12-04.
- **Preserved Materials**: `docs/materials/2026-12/20261204-review-verified-rules`
- Target Docs Blueprint: `PROP-review-verified-rules-target` (Living Spec targets for this plan and reconcile.md)

Rule status is computed (`CAP-DOCS-contract-evidence`): `planned` or `partial` by an in-text marker, else
`implemented` with a counted contract test, else `unverified`. At the Planning head 176 of 716 rules were
`unverified`, and about 149 of them outside `CAP-VIEW-repository-viewer` are not missing tests: they state agent
guidance carried by bundle assets, or judgments review makes. Because both kinds share `unverified`, its count does
not say which rules lack a test that should exist.

A bare in-text `[review]` marker, read like `[partial]`, gives such rules a computed `review` status ranked below
`implemented`, so `unverified` means only a missing test and `devkit docs evidence --status unverified` becomes a work
queue (`ADR-review-rule-status`).

## 2. User Stories

- **US-1**: As an agent maintaining capabilities, I want to mark a rule whose verification needs an agent or a human
  as `[review]`, so that it no longer reads as a missing test.
- **US-2**: As an agent planning test work, I want `devkit docs evidence --status unverified` to list only rules that
  lack a test they should have, so that I can act on the list directly.
- **US-3**: As a reviewer, I want a notice when a `review`-marked rule gains a counted test and a hygiene notice for a
  malformed marker, so that stale or broken markers get cleaned up without blocking anything.

## 3. Non-Goals

1. **Scope Excluded**: a reason kind or free text inside the marker (`[review: guidance]`); a reason argument is a
   malformed marker.
2. **Scope Excluded**: converting any rule to prose or deleting a rule during the backfill (user decision); a rule
   that states no obligation is rewritten only in a separate change.
3. **Scope Excluded**: writing new tests for the backfilled rules; `test-missing` rules stay unmarked and
   `unverified`.
4. **Scope Excluded**: changing the counted-test meaning of `covered`, `uncovered` and `--uncovered`.
5. **Scope Excluded**: the `CAP-VIEW-repository-viewer` rules (handled by `SPEC-frontend-contract-evidence`) and any
   edit under `docs/decisions/` (handoff wrote the ADR pointers).
6. **Scope Excluded**: a parse memo format version change; the memo fingerprint covers the parser source.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The parser reads a bare `[review]` marker and its lookalikes
- **Given** a capability whose rules carry `[review]` in each accepted position (`**N**: [review]`, `**N.** [review]`,
  `**N** [review]`) and lookalikes `[review: x]`, `[review x]` and `[review` without a closing bracket
- **When** the document is parsed and its parse memo entry is encoded and decoded
- **Then** each valid rule record has `marker` `review`, `work` null and `malformed` false, each lookalike has
  `marker` `review`, `work` null and `malformed` true, `review` text elsewhere on the line is no marker, and the
  decoded records equal the parsed ones.

### [AC-02] Status ranks implemented above review
- **Given** rules with markers `planned`, `partial`, `review` (valid and malformed) or none, each with counted tests,
  only excluded tests or no tests
- **When** the status is computed with a collection and without one
- **Then** the status follows the order `planned`, `partial`, `implemented`, `review`, `unverified`: a `review` rule
  with a counted test is `implemented`, without one `review`; without a collection a `review` rule has no status; the
  status list is `implemented`, `unverified`, `planned`, `partial`, `review`.

### [AC-03] Evidence and show report the review marker and status
- **Given** a capability with a `review`-marked rule without counted tests beside planned, partial, implemented and
  unverified rules
- **When** `devkit docs evidence <CAP ID>` runs in text and JSON, and `devkit docs show <rule ID>` runs
- **Then** the rule's line reads `status=review marker=review`, `[EVIDENCE_SUMMARY: ...]` carries `review=<n>` right
  after `partial=`, the JSON `summary.statuses` has the key `review`, the five status counts add up to `rules`, and
  `[RULE_STATUS: ...]` reads `status=review marker=review`; with a failed collection `show` prints `status=-` for it.

### [AC-04] A tested review marker raises `RULE_REVIEW_TESTED`
- **Given** a `review`-marked rule with at least one counted test
- **When** `devkit docs evidence` selects it (also with `--strict`), or `devkit docs show <rule ID>` runs
- **Then** its status is `implemented`, exactly one `NOTICE` `RULE_REVIEW_TESTED` per such rule of the selection after
  filtering and before paging names the rule ID with `[TARGET]` `<path>:<line>` and a `[FIX]` removing `[review]`, and
  the exit code is `0`, `--strict` included.

### [AC-05] `--status` selects rules by computed status
- **Given** a selection with rules of several statuses
- **When** `devkit docs evidence --status review --status unverified` runs, alone and with `--area`, `--uncovered` and
  `--limit`
- **Then** only rules whose status is one of the named values are reported, the summary, `[PAGE: ...]` `total` and
  `[NEXT_CMD: ...]` (which repeats the `--status` options) count what it keeps; `--status bogus` exits `2` with
  `ARGUMENT_INVALID` before any collection runs.

### [AC-06] Hygiene reports a malformed review marker
- **Given** a workspace with the spec bundle and capability rules carrying `[review: x]` and a valid `[review]`
- **When** `devkit rules check -p hygiene` runs over the workspace
- **Then** it returns exactly one `NOTICE` `SPEC_REVIEW_MALFORMED` naming the malformed rule's `<CAP ID>#<slug>` with
  `[TARGET]` its path and line, nothing for the valid marker, and exits `0`; the linter phase reports nothing.

### [AC-07] Guidance names the marker and its criterion
- **Given** the bundle assets `capability-writing`, the capability template, `spec-sync`, `reconcile-reviewer` and the
  drift-reconciliation playbook
- **When** they are read after `devkit sync`
- **Then** each names `[review]`: the authoring assets with its criterion, `spec-sync` and `reconcile-reviewer` with the
  `--uncovered` run over the delivered rule IDs, `review` as satisfied, the three outcomes and the P2 for a marker the
  criterion excludes, and the playbook reads a `review` rule as no coverage gap; `devkit sync --check` exits `0`.

### [AC-08] Backfill judges each unverified rule once
- **Given** the `unverified` rules outside `CAP-VIEW-repository-viewer` re-derived at the Development head after the
  marker feature lands and before any marker is added
- **When** each is judged once against the criterion of `CAP-DOCS-document-model` section 3.6 and the `review` ones
  are marked `N. **Name**: [review] <rule text>`
- **Then** the table in `materials/` has one row per rule (rule ID, outcome, one-line reason),
  `devkit docs evidence --status unverified -n 0 --format json` lists exactly the `test-missing` rules plus the
  `CAP-VIEW-repository-viewer` rules still `unverified`, `--status review` lists exactly the `review` rules, and no
  rule text other than the marker changed.

## 5. Source Proposal Notes

Spike answers and design carried from the handed-off proposal, settled by the user and recorded in
`ADR-review-rule-status`; the planned rules are `CAP-DOCS-document-model` section 3.6 rule 11,
`CAP-DOCS-contract-evidence` section 3.4 rules 4-7, `CAP-GOV-spec-rules` section 3.18 rule 5 and
`CAP-DLV-delivery-workflows` section 3 rule 18; `PROP-review-verified-rules-target` lists the non-rule changes,
their retirement and the backfill.

- **Marker** (user): bare `[review]`; an argument or a missing `]` is malformed, still reads as `review` and raises
  `SPEC_REVIEW_MALFORMED`. One marker per rule: never beside `planned` or `partial`.
- **Precedence** (user): a counted test of any evidence source outranks the marker; `RULE_REVIEW_TESTED` never changes
  the exit.
- **Backfill** (user): no prose conversion; every rule is marked `review` or left `test-missing`.
- **Reconcile**: `spec-sync` runs `devkit docs evidence <rule ID>... --uncovered` over the delivered rule IDs and
  accepts status `review`; `reconcile-reviewer` reports P2 for a listed rule without a test, a fitting `[review]` or a
  stated reason, and for a `[review]` the criterion excludes.

### Assumptions

1. `RULE_REVIEW_TESTED` is raised by both commands through one shared service and, for `show`, once per shown rule;
   the `--strict` exit never counts it because it is a `NOTICE` (`ARCH-08-1-agent-output` section 6).
2. `--status` values are validated by the use case before the index loads, so an unknown value never costs a
   collection; the use case receives a tuple of statuses (empty for no filter).
3. Main already merged `SPEC-frontend-contract-evidence`: source tests count through the shared evidence index, so the
   status needs no source-specific code; the backfill inventory excludes the viewer rules still unverified.
