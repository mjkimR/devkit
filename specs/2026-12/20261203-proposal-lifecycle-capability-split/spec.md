---
id: SPEC-proposal-lifecycle-capability-split
title: Split CAP-DLV-proposal-lifecycle into single-capability documents
summary: Splits CAP-DLV-proposal-lifecycle into one capability document per capability and repoints live references, so rule IDs later derive once from final single-capability documents.
status: completed
created: 2026-12-03
decomposed_from: PROP-capability-contract-status
related_capabilities:
  - CAP-DLV-proposal-planning
  - CAP-DLV-delivery-workflows
  - CAP-DOCS-document-model
related_usecases:
  - UC-plan-and-hand-off-a-proposal
workflow: sdd-spec-feature
---

# [SPEC-proposal-lifecycle-capability-split] Split CAP-DLV-proposal-lifecycle into single-capability documents

## 1. Problem Statement & Motivation

Handed off from proposal PROP-proposal-lifecycle-capability-split on 2026-12-03.
- Target Docs Blueprint: `PROP-proposal-lifecycle-capability-split-target` (Living Spec targets for this plan and reconcile.md)

The old and new capability IDs are written as plain text in this bundle: `devkit rules fix` rewrites a backticked
alias to its canonical ID, which would erase the mapping this spec states.

### 1. Background & Hypothesis

This spec is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd). That
draft found that capability documents must describe current behavior only, so accepted direction lives in separate
prose, and that links between a rule, its decisions, its code and its verifying tests are loose and document-level.
Its direction gives each bold-named capability rule a stable slug ID derived from the rule name
(`PROP-capability-rule-ids`).

The capability CAP-DLV-proposal-lifecycle mixes several capabilities in one 567-line document: proposal authoring
(`new`, `padr`, `check`), acceptance (`accept`, `accept-plan`, `report`, decision boundaries), handoff and prune, and a
duplicate approach precondition. Rule IDs derived from such a document would have to move again after any split, so
the split must land first. `FB-proposal-lifecycle-capability-holds-mechanism-detail` is the history of how much
mechanism detail the capability holds; this split keeps that level.

## 2. User Stories

- **US-1**: As an agent reading a proposal contract, I want one capability document per command group (authoring,
  acceptance, handoff) so that I read only the contract of the command I run and later rule IDs stay stable.
- **US-2**: As a maintainer, I want every live reference to name the successor that owns the cited text so that
  `devkit docs resolve` and `RULE-document-reference` lead to the right contract without an alias hop.

## 3. Non-Goals

1. **Scope Excluded**: changing any rule, interface, code, exit status or output meaning; the split moves text and
   only narrows a shared sentence's subject or a section pointer.
2. **Scope Excluded**: assigning rule slug IDs, status markers or evidence links (`PROP-capability-rule-ids` and the
   rest of the capability contract status milestone); hand-maintained status documents, stored status reports or blocking
   checks for planned rules; usecase-derived status display in the viewer.
3. **Scope Excluded**: changing what a decision, a completed spec or a material states. ADR and spec feedback files
   change only by the alias reference repair; completed spec bundles outside `feedback/`, `docs/materials/` and
   `docs/proposals/` stay as written and resolve through the alias.
4. **Scope Excluded**: package source, tests, guides, skills and agent assets; none names the old ID.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Three successor capabilities replace the mixed document
- **Given** the base holds the single document CAP-DLV-proposal-lifecycle
- **When** the split lands
- **Then** `docs/capabilities/delivery/` holds CAP-DLV-proposal-authoring, CAP-DLV-proposal-acceptance and
  CAP-DLV-proposal-handoff (the renamed file, whose `aliases` list CAP-DLV-proposal-lifecycle), no file declares the
  old ID as its `id`, and `uv run devkit docs resolve CAP-DLV-proposal-lifecycle` resolves to CAP-DLV-proposal-handoff
  with exit `0`

### [AC-02] Each successor holds its command group with the shared text placed by the blueprint
- **Given** the placement rules of `PROP-proposal-lifecycle-capability-split-target` §1.1 and §1.2
- **When** a reader opens a successor
- **Then** CAP-DLV-proposal-authoring holds the `new`, `padr` and `check` options, output, library and codes;
  CAP-DLV-proposal-acceptance holds `accept`, `accept-plan`, `report`, the Host authority paragraph, the review
  briefing and its code table and the policy-aware decision boundaries; CAP-DLV-proposal-handoff holds §4.1 to §4.8
  with their current titles plus §4.9 for the composed `devkit spec proposal handoff <slug> --effort`; each successor
  lists `usecases: [UC-plan-and-hand-off-a-proposal]` and the entrypoints the blueprint §1.2 names, and names the
  other two successors and `CAP-DLV-proposal-planning` as Out-of-Scope owners

### [AC-03] No normative text is lost or changed
- **Given** the base text of CAP-DLV-proposal-lifecycle
- **When** each base line holding a rule, option row, output line, library line or code row is looked up in the
  three successors
- **Then** every such line except the deleted "Approach precondition" section appears in at least one successor
  verbatim or with only its subject narrowed to that successor's commands, and a code row shared by two command
  groups appears in each with only that group's condition

### [AC-04] The approach precondition has one owner
- **Given** `CAP-DLV-delivery-workflows` "Adaptive development applicability" states the `SPEC_LIFECYCLE_INACTIVE`
  refusal for creation, acceptance and handoff
- **When** the split lands
- **Then** no successor has an "Approach precondition" section, each successor's Out-of-Scope names
  `CAP-DLV-delivery-workflows` for it, and the `CAP-DLV-proposal-planning` stub of that name points there

### [AC-05] Live references name the owning successor
- **Given** the inbound references listed in `PROP-proposal-lifecycle-capability-split-target` §1.3
- **When** `rg -n CAP-DLV-proposal-lifecycle docs specs` runs after the split (`devkit docs refs` follows the alias
  and lists every reference to CAP-DLV-proposal-handoff, so it cannot show leftovers)
- **Then** outside `docs/materials/`, `docs/proposals/`, completed spec bundles and this bundle it finds only the
  `aliases` entry of CAP-DLV-proposal-handoff and plain-text quotes in spec `feedback/` files, and the
  `UC-plan-and-hand-off-a-proposal` `capabilities` list, the `CAP-HARN-command-mount` command rows, the
  `CAP-DLV-proposal-planning` pointer stubs and summary, `CAP-DLV-delivery-workflows`, `CAP-DLV-project-policy` and
  `ADR-namespace-milestone-roots` each name the successor the blueprint §1.3 assigns

### [AC-06] Decision and feedback files change only by reference repair
- **Given** the five ADRs and five spec feedback files that cite the old ID
- **When** `git diff 9ce43197d -- <file>` is read for each
- **Then** every changed line differs only in a document ID (and, for `ADR-namespace-milestone-roots`, the section
  number after that ID), and `uv run devkit rules check` exits `0`

## 5. Assumptions

- The new files are `docs/capabilities/delivery/CAP-DLV-proposal-authoring.md` and
  `docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md` beside the renamed
  `docs/capabilities/delivery/CAP-DLV-proposal-handoff.md`, matching `area: delivery`.
- `created_at` of the renamed file keeps `2026-11-10`; the two new files take `2026-12-03`.
- The "Host-authorized proposal lifecycle CLI" (its `accept-plan` part), "Proposal review briefings and combined
  acceptance" and "Policy-aware decision boundaries" sections become numbered §4 subsections of
  CAP-DLV-proposal-acceptance; the `CAP-DLV-proposal-planning` stubs of the same names keep their headings and point
  at them.

## 6. Source feedback

- `FB-proposal-lifecycle-capability-holds-mechanism-detail` (resolved; history for the mechanism level kept here).
