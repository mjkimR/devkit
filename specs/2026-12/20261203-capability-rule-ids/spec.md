---
id: SPEC-capability-rule-ids
title: Stable slug IDs for capability rules, addressable by resolve and refs
summary: Gives every bold-named capability rule a stable CAP-X#slug ID derived from its name and makes devkit docs resolve and refs address it, so evidence and lookup can point at single rules.
status: planned
created: 2026-12-03
depends_on:
  - SPEC-proposal-lifecycle-capability-split
decomposed_from: PROP-capability-contract-status
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-capability-rule-ids] Stable slug IDs for capability rules, addressable by resolve and refs

## 1. Problem Statement & Motivation

Handed off from proposal PROP-capability-rule-ids on 2026-12-03.
- **Preserved Materials**: `docs/materials/2026-12/20261203-capability-rule-ids`
- Target Docs Blueprint: `PROP-capability-rule-ids-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built, and links between
a rule, its decisions, its code and its verifying tests are loose and document-level. At this Planning head the Living
Spec holds 59 CAP documents (about 14k lines) with 650 column-0 numbered rules carrying a bold name, 57 of which cite
an enforcing check (`Check:` or `RULE-`) in their own text; the draft's 654 and 33 do not reproduce
([evidence](../../../docs/materials/2026-12/20261203-capability-rule-ids/rule-id-planning-evidence.md)).

Rules in capability documents are bold-named and numbered but have no address of their own: references, evidence and
lookups can only point at a whole document. Sequence numbers change when rules are inserted, so they cannot serve as
stable IDs.

Hypothesis (inherited): when each capability rule has a stable ID, evidence tests point at that ID, status is computed
from those tests and from a visible in-text marker, and accepted direction is written in place with that marker,
agents read one contract for both current behavior and the direction to stay compatible with, and evidence gaps become
measurable instead of anecdotal.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Stable slug IDs for capability rules, addressable by resolve and refs so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Q1**: Slug derivation: how does a rule name map to `<CAP ID>#<slug>` (normalization, collision handling inside one document), and what happens to a slug when a rule is renamed (alias, `devkit rules fix` rewrite, or a check)?
- **Q5**: Which feature owns rule-ID resolution in `devkit docs resolve` and `devkit docs refs`, and which `feature_dependencies` edges in `.devkit/architecture.toml` that requires? (The lookup and report part of the parent's Q5 belongs to `PROP-rule-status-lookup`.)

### 3. Proposed Design & Impact

Decided direction inherited from the parent (user), numbered as in the parent:

1. Capability documents become status-marked target contracts. Existing bold-named numbered rules get stable slug
   IDs, `<CAP ID>#<slug>`, derived from the rule name and never from sequence numbers; `devkit docs resolve` and
   `devkit docs refs` address them.
9. The document-level capability `status` (`draft | active | deprecated`) keeps its lifecycle meaning, distinct from
   computed rule status.

Scope:

- Derive `<CAP ID>#<slug>` from each bold rule name: normalization, collisions inside one document, and rename behavior.
- Extend the document model and `devkit docs resolve`/`devkit docs refs` to rule IDs.
- Add a `RULE-*` check for rule-ID validity and uniqueness.
- Update the `capability-writing` instruction and the capability template.
- Apply across all CAP documents wherever derivation needs rule-name edits.

Sequencing: Depends on `SPEC-proposal-lifecycle-capability-split`. Precedes `PROP-contract-test-marker` and `PROP-planned-rule-markers`.

#### Planning decisions

Q1 and Q5 are settled by `ADR-capability-rule-ids` and `ADR-rule-references`; the target documents are in
`PROP-capability-rule-ids-target` and the measurements in [evidence](../../../docs/materials/2026-12/20261203-capability-rule-ids/rule-id-planning-evidence.md).

- **Q1, derivation**: a rule is a column-0 numbered item whose text starts with a bold span, in any section; its slug
  is computed from the bold span only (code spans unwrapped, apostrophes dropped, ASCII-folded, lowercased, other
  runs to `-`). IDs are purely computed: no anchors are added to the 650 rules. Bullets, nested items and the 93
  unnamed numbered items get no ID. Fenced and indented code and HTML comments never yield rules.
- **Q1, collisions**: a slug shared by two rules of one document is an error, never auto-suffixed; the one current
  collision is removed by renaming `Identity` in section 4.4 of `CAP-VIEW-repository-viewer` to
  `Supersession identity`.
- **Q1, renames** (user, q1 option a): a rename changes the ID and no rule alias exists. The author updates
  citations in the same change; `RULE-document-reference` reports stale citations in current documents, steering
  files and quick references, and the later contract marker rejects stale test markers. Stale citations in bundle
  assets, source comments, docstrings and historical files are not reported and stop resolving.
- **Q5, owner**: `devkit_docs.features.documents` owns the grammar, rule records, index and `resolve`/`refs`;
  `devkit_docs.features.governance` owns both checks over its existing edge. No `feature_dependencies` edge and no
  `public_modules` entry changes in `.devkit/architecture.toml`: the grammar and slug function go into the public
  `models.ids`, so the later proposals import one implementation.
- **Q5, surface**: `resolve CAP-X#slug` prints `[CAP_RULE: …]` with `document_status` (JSON `rules`; `status` stays
  free for the computed rule status of `PROP-rule-status-lookup`); `refs CAP-X#slug` narrows to the rule's citations
  (`in`) or its extent (`out`, which ends where the list item ends); reference objects gain `rule`; new codes
  `DOCS_RULE_UNRESOLVED` (input error) and `DOCS_RULE_DUPLICATE` (maintenance), both exit `2`. Any fragment after a
  capability ID is a citation, so a malformed one is reported rather than ignored; the memo stores the new fields
  under a new format version.
- **Checks**: new `RULE-capability-rule-ids` (linter, error: empty or duplicate slugs) and an extended
  `RULE-document-reference` (error: a malformed fragment or a citation of an undeclared slug; the bracket fix
  converts the whole citation).
- **Placeholders**: once fragments parse, an exact span holding a sample ID with a fragment cites a missing document;
  Development rewrites those left in current documents into the non-ID form `<CAP ID>#<slug>` (hence
  `docs/proposals/` in `owns`, for that editorial repair only). No notice is added for unnamed items, and
  neither rule has a fix.
- **Interfaces for later proposals**: the slug ignores text after the bold span, so a planned or partial marker sits
  after it (`PROP-planned-rule-markers`); IDs are `[a-z0-9-]` after `#`, safe as the string argument of a pytest
  marker (`PROP-contract-test-marker`); the rule extent gives in-rule citations to `PROP-rule-status-lookup`.
- **Size**: one spec and one task kind in one package plus four capability documents and two bundle assets; `L`
  holds. `dev_effort` stays `medium`.

Non-Goals:

- Hand-maintained status documents or status fields.
- Storing generated status reports, test results or per-rule verification SHAs.
- Blocking checks for planned rules without work.
- Usecase-derived status display in the viewer (deferred by the user; a later proposal may add it).
- Status, evidence markers, planned markers or the rule lookup (sibling proposals).
- Viewer links for rule citations (the viewer renders them as plain code).
- A rule-level MCP tool; `devkit-docs` has no MCP adapter.

Transition cost is not a constraint (user).

### 4. Lifecycle & Retirement Criteria

- Decomposed from ~~PROP-capability-contract-status~~ into `MS-capability-contract-status`; the parent draft is deleted in
  the decomposition commit.
- On acceptance: `devkit spec proposal accept capability-rule-ids --by user` (after Planning, or `--direct` for an eligible draft)
  and handoff with `devkit spec proposal handoff capability-rule-ids`; decisions become ADRs at handoff.
- On rejection: `status: rejected` only, with the user's reason in the commit message; a later hygiene pass writes the
  rejection ADR and deletes the proposal.

