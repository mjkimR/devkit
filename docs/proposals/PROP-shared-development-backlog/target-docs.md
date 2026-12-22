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
  - file: docs/capabilities/delivery/CAP-DLV-proposal-handoff.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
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
- **Stale requests**. WHEN reviewing an aged request, the Host MUST preserve it until an
  authorized transfer, disposition or verified delivery justifies retirement.
- **Retirement safety**. IF a required decision, reference or open follow-up lacks a durable
  destination, the Host MUST keep the source recoverable.

In `CAP-DLV-adaptive-development`:

- **Lightweight workspace**. WHEN Adaptive takes ownership of a queued request, the Host
  MUST establish a discoverable `work.md` in `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` with a
  free-form body. Keep decision notes, experiments and other supporting files optional.
- **Durable outcome**. WHEN Adaptive work completes a queued request, the Host MUST retain
  its outcome and verification reference independently of the replaceable current context.
- **Dependent choices**. WHEN evidence invalidates a retained assumption, the Host MUST
  identify the choices that rely on it and show the reason for reconsideration.
- **Context rotation**. WHEN replacing current context, the Host MUST preserve recovery facts
  for every unfinished task and links to the durable decisions still needed for resumption.
  Revise “Current context record” to allow pointers only where recovery and existing extension
  checks remain equivalent. Keep the inline path for work without a workspace.

In `CAP-DLV-proposal-handoff`, document both transfer destinations.

- **Adaptive transfer**. WHEN the verified workspace assumes ownership, the Host MUST retire
  the neutral draft and preserve lookup from its former identity.
- **Return to queue**. WHEN a user returns unfinished work, the Host MUST link its inactive
  workspace to a single queued successor.
- Preserve formal SDD handoff and its existing moves for feedback, materials and decisions.
  Cover failure before removal and retry after interruption.

In `CAP-DLV-delivery-workflows` and `CAP-DLV-proposal-authoring`, separate neutral capture
from guarded SDD creation. Preserve existing SDD bindings and approvals. In
`CAP-DLV-spec-bundles`, document workspace name collisions and the SDD anchor boundary.

In `CAP-DOCS-document-model` and `CAP-DOCS-document-lookup`, specify identity, namespaces,
lookup by former ID, active and paused discovery, and completed history.

- **Ambiguous identity**. IF the same workspace contains both entry documents, discovery
  MUST report the conflict before any automatic assignment.

In `CAP-GOV-spec-rules`, document how rule selection handles mixed workspaces.

- **Workspace checks**. WHERE a valid Adaptive workspace is present, checks MUST retain
  common reference and document validation without requiring SDD lifecycle records.
  Keep SDD coverage, progress and lifecycle checks for formal work, including damaged Units.

## 2. Use Cases Plan

Extend `UC-advance-an-idea` with parking and later finding an undecided request.
Extend `UC-route-development-intent` with default and explicit pickup, interrupted pickup,
and resume after a default change. Include an Adaptive-only outcome.
Trace a retired request after the checkpoint changes, revisit a choice from new evidence
and resume another paused task without restoring the old queue. Include the immediate
Adaptive path without a directory and a returned request with preserved workspace history.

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
discoverable before a team chooses an approach. After transfer, both approaches retain
work under `specs/`. Adaptive keeps a free-form workspace and SDD keeps its formal Unit.
