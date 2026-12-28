---
id: SPEC-milestone-owned-membership
title: Keep proposal membership inside milestones
summary: "Milestones list their proposals and document rules prevent external milestone references, including body text."
status: completed
created: 2026-12-28
related_capabilities: [CAP-DLV-backlog-and-milestones, CAP-DLV-proposal-authoring, CAP-DOCS-document-model, CAP-GOV-spec-rules, CAP-VIEW-repository-viewer]
related_usecases: [UC-route-development-intent, UC-keep-the-living-spec-consistent]
workflow: sdd-spec-feature
---

# [SPEC-milestone-owned-membership] Keep proposal membership inside milestones

## 1. Problem Statement & Motivation

**Purpose.** Let maintainers reorganize and retire roadmap themes without editing proposals or leaving references in lasting documents. Proposal metadata currently owns placement. Authors can also copy milestone identifiers into prose, making unrelated readers depend on a temporary plan.

## 2. User Stories

- **US-1** A maintainer can group proposals in the roadmap and still find and assess the work during intake and close review (`UC-route-development-intent`).
- **US-2** An author gets an actionable error when a document outside the roadmap starts depending on a milestone (`UC-keep-the-living-spec-consistent`).

## 3. Non-Goals

**Scope Excluded** Changes to milestone readiness, authority to close a milestone, unit prerequisites, viewer layout or the substance of historical decisions. Do not rewrite completed work to reconstruct memberships.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Assign proposals from one milestone

- **Given** two proposal anchors and a global or namespace milestone, following the owner's direction for this task to reverse `ADR-roadmap-and-milestones-ledger` §4
- **When** an author lists their exact IDs in the milestone's optional `proposals` list
- **Then** the graph exposes two outgoing references and the inverse lookup finds the milestone without edits to the proposals. Omission or an empty list yields zero members. Milestone prerequisites remain independent.

### [AC-02] Reject invalid membership

- **Given** a misplaced list, non-list, repeated ID, missing target, non-proposal target or two milestones claiming one proposal
- **When** the author checks the affected documents
- **Then** `RULE-document-reference` reports an error and the check fails. Preserve one placement at most per proposal as in the previous scalar model.

### [AC-03] Reject references anywhere in external documents

- **Given** the owner's instruction to keep concrete milestone IDs out of other documents and the scratchpad exception in the follow-up
- **When** a checked non-milestone document contains a milestone ID in frontmatter, plain prose, a code span or a link, or uses the former `milestone` field
- **Then** the rule reports the offending source and fails even for a resolvable ID. Milestone documents may cite one another. Syntax placeholders without a concrete ID stay valid. Apply the same check to historical Markdown. Replace its concrete IDs with descriptions and remove old placement fields while retaining the meaning and existing non-Markdown evidence.

The owner's exception allows a milestone ID in the `.devkit/adaptive-dev.md` scratchpad without creating membership. A milestone file path in `targets[].file` in `reconcile.md` or `target-docs.md` records a filesystem change and remains valid. The check still rejects an ID in the prose of either record.

### [AC-04] Keep work independent through creation and transfer

- **Given** the previous creation option in `CAP-DLV-proposal-authoring` and preservation duties in `INV-request-ownership#milestone-membership`
- **When** a maintainer creates a proposal, hands it off to SDD or transfers a queued request to an Adaptive workspace
- **Then** creation accepts no milestone option and writes no placement. Consumption removes the proposal from its milestone without creating a spec member, copying the milestone ID outside the roadmap or changing closure assertions. Other members and direct unit prerequisites retain their meaning.

### [AC-05] Preserve roadmap and review outcomes

- **Given** a milestone listing one unsettled proposal and an unassigned proposal outside it
- **When** a reader opens the roadmap or a maintainer reviews the milestone under `CAP-DLV-backlog-and-milestones` §3.2
- **Then** both identify only the listed member. Closed milestone hygiene still flags eligible unsettled members. Removing the last member neither certifies delivery nor changes milestone status.
