---
id: PROP-shared-development-backlog-target
title: Target Living Spec Structure for PROP-shared-development-backlog
status: draft
proposal: PROP-shared-development-backlog
created_at: 2026-12-22
targets:
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
  - file: docs/usecases/delivery/UC-route-development-intent.md
  - file: docs/development/reference/adaptive.md
  - file: docs/development/reference/spec.md
---

# [Blueprint] PROP-shared-development-backlog — Shared backlog

## 1. System Capabilities Plan

In `CAP-DLV-backlog-and-milestones`, revise §3.1 to separate intake from formal planning.

- **Deferred request**. WHEN a user queues a request under either approach, the Host MUST
  retain it in the repository under a stable identity without requiring a delivery choice.
- **Common lookup**. WHEN listing outstanding work, the Host MUST include unassigned items
  and identify any existing task or proposal binding.
- **Single pickup**. IF pickup fails or another session has claimed the request, the Host
  MUST preserve the last valid owner and prevent a second actionable copy.
- **Milestone evidence**. WHEN reviewing a milestone, the Host MUST distinguish verified
  outcomes from dropped, transferred and unfinished requests across both approaches.

In `CAP-DLV-adaptive-development`:

- **Durable outcome**. WHEN Adaptive work completes a queued request, the Host MUST retain
  its outcome and verification reference independently of the replaceable current context.

In `CAP-DLV-delivery-workflows` and `CAP-DLV-proposal-authoring`, define the boundary between
neutral capture and guarded SDD creation. Preserve existing SDD checks for bound work.
In `CAP-DOCS-document-model`, specify identity, placement, lookup and reference continuity
for the representation chosen during Planning.

## 2. Use Cases Plan

Extend `UC-advance-an-idea` with parking and later finding an undecided request.
Extend `UC-route-development-intent` with default and explicit pickup, interrupted pickup,
and resume after a default change. Include an Adaptive-only outcome.

## 3. Architecture & Decision Impact

Review `ADR-roadmap-and-milestones-ledger` for assumptions tying membership to proposals.
Decide during Planning whether a superseding decision is needed. Keep one repository source
of truth and preserve legacy references.

## 4. Development Conventions & Governance

Teach both entry guides how to save and retrieve deferred work. Align next-work suggestions
and milestone review with the shared list. Document the difference between saving a candidate
and adopting a planned requirement in both approach references.

## 5. System Before & After Comparison

The existing draft route binds SDD at creation. The proposed route keeps future work
discoverable before a team chooses an approach and preserves its disposition after pickup.
