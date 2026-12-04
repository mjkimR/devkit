---
id: SPEC-planned-rule-markers
title: In-text planned and partial rule markers with relaxed living-spec guidance
summary: Adds visible planned and partial markers on capability rule titles with a non-blocking hygiene notice, and relaxes current-state-only guidance so accepted direction is written in the real contract.
status: in-progress
created: 2026-12-04
depends_on:
  - SPEC-capability-rule-ids
  - SPEC-unmerged-proposal-rejection
decomposed_from: PROP-capability-contract-status
related_capabilities:
  - CAP-DOCS-document-model
  - CAP-DOCS-document-lookup
  - CAP-GOV-spec-rules
  - CAP-DLV-proposal-planning
  - CAP-DLV-delivery-roles
related_usecases:
  - UC-keep-the-living-spec-consistent
workflow: sdd-spec-feature
---

# [SPEC-planned-rule-markers] In-text planned and partial rule markers with relaxed living-spec guidance

## 1. Problem Statement & Motivation

Handed off from proposal PROP-planned-rule-markers on 2026-12-04.
- **Preserved Materials**: `docs/materials/2026-12/20261204-planned-rule-markers`
- Target Docs Blueprint: `PROP-planned-rule-markers-target` (Living Spec targets for this plan and reconcile.md)

### 1.1 Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That draft found that
capability documents must describe current behavior only (`living-spec-writing`; spec constitution §2 calls `docs/`
"the Living Spec: the current capabilities"), so accepted direction lives in separate prose such as a proposal's or
spec's `target-docs.md`. An agent reading a capability cannot see what is accepted but not yet built. Some CAP
documents carry ad-hoc future wording (for example `CAP-COLL-shared-artifacts` and `CAP-HARN-agent-guidance`) without a
convention for it.

Hypothesis (inherited): when accepted direction is written in place on the capability rule with a visible marker,
agents read one contract for both current behavior and the direction to stay compatible with.

### 1.2 Decisions

`ADR-rule-markers` fixes the marker grammar, the rule record and reference fields and the hygiene notices;
`ADR-planned-direction-placement` fixes what Planning writes as planned rules, what `target-docs.md` keeps, who
removes markers and the guidance changes. `PROP-planned-rule-markers-target` holds the exact Living Spec and guidance
text. This spec implements them as accepted; it changes no architecture MUST and adds no feature edge.

### 1.3 Premise check against the base

At the handoff base 6147e6683 `SPEC-capability-rule-ids` and `SPEC-unmerged-proposal-rejection` are completed, so
rule IDs, `@pytest.mark.contract` and the unmerged rejection procedure are in place. No capability document holds
`[planned` or `[partial` text, so no existing text is reinterpreted. The five ad-hoc wording sites of the blueprint
inventory are present as quoted. The spec-pointer guidance line no longer says "current-state Living Spec", so the
`CAP-HARN-agent-guidance` sentence that quotes it is already stale; this spec applies the blueprint wording and
records the drift as feedback instead of widening scope (assumption).

Assumption: the rule record gains a third field besides `marker` and `work`, `malformed` (true when the bracket at the
marker position does not match the grammar), because `ADR-rule-markers` 8 needs to tell a `partial` with an argument
from a valid one and the record keeps no marker text. It is a record attribute stored in the parse memo, not a new
JSON key.

## 2. User Stories

- **US-1**: As an agent reading a capability, I want rules not yet built to carry a visible `[planned: <ID>]` marker
  naming the work that delivers them, so that I design toward them without mistaking them for current behavior.
- **US-2**: As a Planning worker, I want to write the rules my proposal adds or replaces in their owner capability
  documents, with my write scope and worker inspection admitting those files, so that accepted direction lives in the
  contract.
- **US-3**: As a maintainer, I want non-blocking hygiene notices for planned rules whose work is missing or ended and
  for malformed `partial` markers, so that leftovers surface without blocking commits or CI.
- **US-4**: As a later proposal that computes rule status, I want the parsed marker on the rule record and the marker
  reference flagged, so that status can be computed from them.

The postcondition of `UC-keep-the-living-spec-consistent` changes: the Living Spec also holds accepted direction
marked on its rules.

## 3. Non-Goals

1. **Scope Excluded**: hand-maintained status documents or status fields, and stored status reports, test results
   or per-rule verification SHAs.
2. **Scope Excluded**: any blocking check for planned rules; the new advisories are notices.
3. **Scope Excluded**: computing rule status from markers or tests, exposing `marker` and `work` in `devkit docs
   resolve` JSON `rules` items, and reconcile rule evidence (the scope of the dependent proposals
   `PROP-rule-status-lookup` and `PROP-reconcile-rule-evidence`).
4. **Scope Excluded**: usecase-derived status display in the viewer.
5. **Scope Excluded**: the rejection procedure (`SPEC-unmerged-proposal-rejection` owns it; `CAP-DLV-proposal-planning`
   rule 9 is not changed here).
6. **Scope Excluded**: converting existing ad-hoc wording into markers; none sits on a rule or names accepted work.

## 4. Acceptance Criteria & Behavioral Contracts

Example IDs below (PROP-x, SPEC-y and the like) are fixtures, written as plain text.

### [AC-01] Marker grammar on capability rule lines

- **Given** a capability document whose column-0 bold-named numbered items read `1. **A**: [planned: PROP-x] text`,
  `2. **B.** [planned: SPEC-y] text`, `3. **C** [partial] text` and `4. **D**: [planned: PROP-x] [partial] text`
- **When** the document is parsed (`parse_document`)
- **Then** the rules have `marker` `planned`, `planned`, `partial`, `planned`, `work` PROP-x, SPEC-y, null, PROP-x,
  `malformed` false, and the slugs `a`, `b`, `c`, `d` of the bold names alone; the second bracket on D is rule text.

### [AC-02] Lookalikes and examples never parse as valid markers

- **Given** a capability body with the marker text inside a fenced block, an indented code block, an HTML comment, a
  bullet, a nested item, an unnamed numbered item, a prose paragraph, a rule written `**E** [planned: PROP-x]: text`
  (a link label), a rule written `**F**: [partially done]`, and a non-capability document holding a canonical marker
- **When** each is parsed
- **Then** none yields a marker; and rules written `**G**: [planned]`, `**H**: [planned: PROP-a PROP-b]`,
  `**I**: [planned - PROP-x]` and `**J**: [partial: PROP-x]` yield marker `planned`, `planned`, `planned`, `partial`
  with `work` null and `malformed` true.

### [AC-03] The marker's work ID is a flagged body reference

- **Given** rule `1. **A**: [planned: PROP-x] text` at line L of capability CAP-A-x
- **When** the document is parsed and `devkit docs refs PROP-x --direction in --format json` runs on a workspace where
  PROP-x exists
- **Then** the capability has one body reference to PROP-x at line L with offsets covering the ID only and `marker`
  `planned`, every other reference has `marker` null, the JSON reference object carries the `marker` key, the parse
  memo round-trips `marker`, `work`, `malformed` and the reference `marker` under a raised format version, and the
  handoff ID rewrite of PROP-x to SPEC-x rewrites the marker to `[planned: SPEC-x]`.

### [AC-04] `RULE-document-reference` never reports a marker reference

- **Given** a capability whose planned rules name a missing PROP-gone, an alias of an existing proposal, and a
  handed-off PROP-done whose SPEC-done exists
- **When** `devkit rules check` runs on it and then `devkit rules fix`
- **Then** the check reports no violation for any marker reference, and the fix rewrites the alias to the canonical
  ID and PROP-done to SPEC-done inside the markers.

### [AC-05] Planned-rule hygiene notices

- **Given** a workspace with the spec bundle installed and capability rules marked `[planned]` (no ID),
  `[planned: ADR-x]`, a rejected proposal, a completed spec, a PROP ID that resolves to nothing, a PROP ID of a
  handed-off proposal whose completed SPEC exists, `[partial: PROP-x]`, and others naming draft, reviewing and accepted
  proposals and draft, planned and in-progress specs
- **When** `devkit rules check -p hygiene` runs over the whole workspace
- **Then** it prints one `NOTICE` per affected rule: `SPEC_PLANNED_WITHOUT_WORK` for the first two,
  `SPEC_PLANNED_WORK_ENDED` for the next four and `SPEC_PARTIAL_MALFORMED` for the partial one, each message naming
  `<CAP ID>#<slug>` and `[TARGET]` `<path>:<line>`; the non-terminal work items raise nothing; the exit code is `0`;
  and a project without the spec bundle gets none of them.

### [AC-06] Worker inspection admits a proposal's planned-rule files

- **Given** a committed proposal unit whose `target-docs.md` `targets` list a capability file under
  `docs/capabilities/`, one under a namespace's `docs/packages/<name>/capabilities/` and a use case file
- **When** `devkit spec worker inspect` derives the scope
- **Then** the scope holds the unit directory (source `unit`) and the two capability files with source
  `planned-rules`, and not the use case file; a proposal without `target-docs.md` keeps only the unit directory.

### [AC-07] The `target-docs.md` scaffold names only what capability bodies cannot carry

- **Given** `devkit spec proposal new <slug> --with-target-docs`
- **When** the scaffold is written
- **Then** its intro names "the Living Spec changes that capability bodies do not carry as planned rules" and its
  §1 placeholder is the blueprint §4 text that directs added and replacing rules into the owner documents.

### [AC-08] Guidance admits planned rules and tells agents to design toward them

- **Given** the docs and spec bundle sources after this change and `devkit sync`
- **When** an agent reads the docs constitution, `living-spec-writing`, `capability-writing`, the capability
  template, the spec constitution §2, `planning.md`, `planning-worker`, the Planning payload, `proposals-catalog.md`,
  `spec-sync`, `backlog.md` and `depth-and-close.md`
- **Then** each carries the blueprint §5 wording: only marked rules state unbuilt behavior, the canonical grammar with
  its colon caveat, planned rules are compatibility constraints implemented only by the work they name, Planning writes
  them and lists their files in `targets`, `spec-sync` removes delivered markers, and decomposition returns and
  supersede or abandon closes remove them; `devkit sync --check` exits `0`.

### [AC-09] The Living Spec reflects the markers and drops ad-hoc direction

- **Given** the capability and use case targets of `PROP-planned-rule-markers-target`
- **When** the change lands
- **Then** `CAP-DOCS-document-model`, `CAP-DOCS-document-lookup`, `CAP-GOV-spec-rules`, `CAP-DLV-proposal-planning`
  and `CAP-DLV-delivery-roles` state the blueprint §1 changes, the five ad-hoc wording sites are rewritten or deleted
  as its inventory says, `UC-keep-the-living-spec-consistent` carries the new postcondition, no capability rule of
  the base carries a marker, and `devkit rules check --ci` reports no violation.
