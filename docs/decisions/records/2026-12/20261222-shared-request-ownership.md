---
id: ADR-shared-request-ownership
title: Separate queued requests from their delivery workspaces
summary: For deferred requests under either approach, we keep a neutral proposal until one verified transfer and preserve its origin in the workspace, to resume after checkpoint rotation, accepting extra validation at retirement.
proposal: SPEC-shared-workspace-backlog
supersedes: [ADR-roadmap-and-milestones-ledger]
status: accepted
created_at: 2026-12-22
---

# [ADR-shared-request-ownership] Separate queued requests from their delivery workspaces

Superseded in part by `ADR-milestone-owned-membership`: copying former milestone placement into a workspace as transfer evidence.

Superseded in part by `ADR-single-owner-backlog`: the interpretation of single validated publication as excluding independent offline draft work in §5. The transfer itself still needs one validated publication.

## 1. Context & Problem Statement

A deferred request may outlive its checkpoint. Binding it to SDD on capture would prevent
an Adaptive-only team from taking it up directly. Losing the original request after the
move would leave a milestone reviewer unable to distinguish a transfer from delivery.

## 2. Decision Drivers

- Keep one owner visible from repository evidence, including after interruption.
- Preserve offline lookup, direct proposal membership and existing SDD approvals.
- Allow an empty Adaptive body and avoid a second queue or delivery ledger.

## 3. Considered Options

- **Checkpoint and formal drafts** retain the current readers but cannot recover an
  undecided request after checkpoint rotation without a formal binding.
- **Explicit neutral proposals and verified transfer (selected)** share identities
  and retain the request at the cost of mixed-tree checks.
- **Independent claim registry** supports direct queries but duplicates ownership and
  requires another publication and recovery protocol.

## 4. Decision Outcome

Keep a neutral request until a verified transition selects its owner. This makes recovery
possible from repository evidence without a second queue.

Supersedes in part `ADR-roadmap-and-milestones-ledger`: the draft-only representation of unstarted requests, the prohibition on carrying historical milestone identity to a workspace, the completed-status-only readiness test for transferred Adaptive work, and the Next work clauses limiting candidates to drafts and treating every incomplete spec as in progress.

- A deferred request may be a neutral proposal under either approach. → `INV-request-ownership#capture` (MUST).
- A single validated publication transfers ownership. → `INV-request-ownership#single-publication` (MUST).
- Adaptive work uses the shared spec layout with a minimal header. → `CAP-DLV-adaptive-development#lightweight-workspace` (MUST).
- A workspace retains historical placement as evidence while direct proposal membership alone counts. → `INV-request-ownership#milestone-membership` (MUST).
- Direct prerequisites move under explicit authority on transfer and return. → `INV-request-ownership#incoming-prerequisites` (MUST), `INV-request-ownership#outgoing-prerequisites` (MUST).
- Recommendations include neutral requests and exclude returned attempts. → `CAP-DLV-backlog-and-milestones#mixed-next-work` (MUST), `INV-request-ownership#returned-is-inactive` (MUST).
- A returned attempt cannot satisfy a prerequisite. A transferred Adaptive completion needs evidence. → `INV-request-ownership#returned-is-inactive` (MUST), `INV-request-ownership#completion-proof` (MUST).

## 5. Consequences

An Adaptive-only checkout can find the outcome after checkpoint replacement. Clients must
understand the mixed tree before editing. Independent clones cannot publish conflicting
claims offline. Formal SDD work retains its existing approval and handoff sequence.
The milestone keeps its two closure confirmations and stores no delivery ledger.

## 6. Confirmation

Check the joined report and direct dependencies in a fresh checkout after a competing
pickup, return, retry and completion. Compare milestone membership before and after
transfer. Run `devkit rules check` and verify the earlier decision's reciprocal pointer
at promotion.
