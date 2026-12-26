---
id: ADR-planning-alternatives
title: Assess alternatives before applying execution limits
summary: For SDD options that a rule would exclude, we separate the human commitment, current execution limit and open means in the existing scenario, to preserve both protection and discretion, accepting a targeted source and review check.
proposal: SPEC-decision-scope-in-planning
status: accepted
created_at: 2026-12-26
---

# [ADR-planning-alternatives] Assess alternatives before applying execution limits

## 1. Context & Problem Statement

A planner can find the governing clause and still rule out a useful design. If the planner keeps the
current behavior, a reviewer who compares only changed behavior sees no reason to investigate.
The next developer can mistake the planner's preference for a human commitment.

## 2. Decision Drivers

- Preserve protected outcomes and freedoms, including those left open across successive edits.
- Keep the contract enforceable until an authorized change takes effect.
- Let another developer recover the distinction without duplicating the source or repeating discovery.

## 3. Considered Options

- **Planning example alone.** Cheap to add. It can disappear into nonbinding notes at handoff.
- **Shared comparison and existing scenarios (selected).** Costs a targeted check even when behavior
  stays the same. Keeps the reading and its effect together.
- **A classification register.** Makes categories easy to scan but duplicates actor, scope and source
  information on every update. A single rule can contain both a protected result and a revisable means.

## 4. Decision Outcome

Use the shared SDD guidance because Planning, the developer and independent review need the same distinction.

- Planners assess a plausible alternative against the applicable commitment and the cost of changing
  the contract before dismissing it. → `CAP-HARN-agent-guidance` the **Assessment of alternatives** draft (MUST).
- The scenario and assignment distinguish the protection, the execution limit and the open means.
  → `CAP-HARN-agent-guidance` the **Scope carried into work** draft (MUST).
- Review examines a disputed exclusion even if the proposed behavior stays unchanged.
  → `CAP-HARN-agent-guidance` the **Review of exclusions** draft (MUST).

## 5. Consequences

A planner can recommend retaining a design on its merits. A reviewer may need to inspect an unchanged rule
and the work behind it. Existing authority, conflict severity and question routes continue to govern adoption.

## 6. Confirmation

Check the shipped guidance and scenario transfer in
`packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py` and
`packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py`.
Review the judgments separately with matched evidence before and after handoff.
