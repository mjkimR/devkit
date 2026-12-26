---
id: MS-decision-discovery
title: Carry human decisions from Planning into Development
summary: "Planning finds what people protected and what they left open. A fresh developer preserves both while the Host uses less context within an agreed time budget."
status: planned
created_at: 2026-12-26
depends_on: []
---

# [MS-decision-discovery] Carry human decisions from Planning into Development

## Goal

Planning identifies settled decisions wherever people recorded them. A fresh developer can apply those
decisions without repeating broad discovery for unchanged scope. Agents can reassess earlier designs
without asking people to approve every reversible choice. They can compare a design that would require
changing a current rule while respecting that rule in execution.
This advances guidance delivery and workflow orchestration in `ARCH-01-introduction-and-goals` §1
and bounded context in §2.

## Exit condition

- For equivalent requests, Planning identifies the same governing clauses and applicable exceptions.
  It distinguishes missing evidence from a completed search that found no applicable decision.
- For the same design question, independent review catches both a missed human commitment and an option
  dismissed solely because the current design excludes it. The planner can explain which effect a person
  protected, which means remain open and what would have to change before adopting an alternative.
- A developer without the Planning conversation reads the assigned original clauses.
  Edits and checks demonstrate that the resulting behavior preserves the protected outcomes and freedoms.
  If evidence is stale or conflicting, the developer flags the affected choice for the Host to resolve
  before relying on that evidence.
- Independent review detects when successive edits together remove a protected freedom.
  It also accepts a change that preserves that freedom without asking the person to decide again.
- On the same tasks, report missed protections and unjustified restrictions separately alongside wrong
  applications and verified results. Compare each with the baseline workflow.
  Savings count only when the changes honor the applicable decisions and pass verification.
  The Host uses fewer context tokens, including follow-ups and rereads.
  Elapsed time from request through verification stays within a budget agreed against the baseline before the trial.
  The comparison also reports total effort across agents.

## Non-goals

- **Scope Excluded**: Changing who may decide or approve a change.
- **Scope Excluded**: Defining or rolling out Steering, Intent and Invariants under `MS-human-decisions`.
- **Scope Excluded**: Using embeddings to find decisions, even after a lookup misses.
- **Scope Excluded**: Keeping a discovery agent active beyond Planning.

## Completion review

Decomposition: pending
Direct proposal work: pending
