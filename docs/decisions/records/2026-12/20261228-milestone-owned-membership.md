---
id: ADR-milestone-owned-membership
title: Keep proposal membership inside milestones
summary: "For independent roadmap changes, we keep proposal membership and milestone IDs inside milestones, to avoid stale planning references in other documents, accepting a reverse lookup for proposal readers and a membership edit when work leaves the backlog."
status: accepted
created_at: 2026-12-28
supersedes:
  - ADR-roadmap-and-milestones-ledger
  - ADR-namespace-milestone-roots
  - ADR-shared-request-ownership
  - ADR-internal-repository-viewer
---

# [ADR-milestone-owned-membership] Keep proposal membership inside milestones

## 1. Context & Problem Statement

Moving a proposal between themes used to change the proposal. Even after handoff removed
the membership field, a milestone ID copied into a decision or a spec could outlive the plan.
Every such mention gave later authors another example to copy and another reference to maintain.

## 2. Decision Drivers

- A roadmap edit should leave the meaning and validity of other documents intact.
- Authors and tools need one place to look up direct membership across namespaces.
- A handoff or transfer should preserve evidence of work without creating a delivery ledger.

## 3. Considered Options

- **Milestone lists and a document reference check (selected)** keep roadmap edits local.
  Proposal readers need to look up the owner.
- **Keep the proposal field and prohibit prose references** preserves direct lookup but still
  couples every member to the lifetime of its theme.
- **Reverse membership alone** simplifies moves but leaves copied IDs in prose and metadata.

## 4. Decision Outcome

- A milestone owns an optional `proposals` list of exact proposal anchor IDs. A proposal has
  at most one owner across all namespaces. The roadmap, scheduling and hygiene checks use
  that same list. → `INV-request-ownership#milestone-membership`
- A transfer or handoff removes the entry. Git retains prior placement. Removing an entry
  proves nothing about delivery. → `INV-request-ownership#absence-is-no-delivery`
- Authors assign proposals in the roadmap after creation. The proposal field and creation
  option disappear together so there is only one way to record membership.
- The reference check rejects concrete milestone IDs in other documents, including frontmatter
  and plain body text. A syntax placeholder names no milestone. Milestones retain their own
  prerequisites and aliases. This implements the priority in `global/intent/milestone-independence`.

Supersedes in part `ADR-roadmap-and-milestones-ledger`: the proposal-side membership field and creation option, incoming membership lookup on a milestone, and clearing that field on drop.

Supersedes in part `ADR-namespace-milestone-roots`: the proposal field and creation flag for cross-namespace membership. Membership still spans roadmap roots.

Supersedes in part `ADR-shared-request-ownership`: copying former milestone placement into a workspace as transfer evidence.

Supersedes in part `ADR-internal-repository-viewer`: the inclusion of specs among roadmap members.

## 5. Consequences

Regrouping work changes only the affected milestones. Proposal readers need the roadmap
to discover placement. Projects upgrading existing documents must move each membership
once and replace external references with the facts their readers need.

## 6. Confirmation

Run `RULE-document-reference` against milestone lists, proposal metadata and prose.
Check that a cross-namespace proposal appears once on the roadmap and leaves it on
handoff without creating a spec member or confirming completion.
