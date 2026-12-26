---
id: PROP-scout-coordinator-value
title: "Assess whether a read-only Scout coordinator improves Planning"
summary: "Compare direct reconciliation, delegated synthesis and active coordination without letting the current SDD depth limit decide the design question."
status: queued
approach: unassigned
created_at: 2026-12-26
milestone: MS-decision-discovery
---

# [PROP-scout-coordinator-value] Assess whether a read-only Scout coordinator improves Planning

## Request

Assess what a short-lived coordinator could save the planner when Scout reports overlap or disagree.
Keep the Host responsible for decisions and verification. Leave the accepted Planning Scout trial intact.

1. Compare the planner reconciling reports directly with a read-only specialist synthesizing the same reports.
   Include a hidden exception, conflicting readings and a simple case where coordination may cost more than
   it saves. Count the planner’s work verifying the summary against original clauses.
2. Examine what active coordination adds beyond synthesis. Introduce a conflict that needs another lookup.
   Compare who detects the gap, redirects the search and checks the answer, and what evidence reaches the Host.
   Assess which risks of concurrent writes also apply to read-only work and which arise from delegation itself.
3. Respect current delegation, isolation and role limits in live trials. Where deeper dispatch is unavailable,
   use permitted sibling roles to replay the synthesis task or compare designs on the same evidence.
   Label observations, estimates and untested effects separately. A replay cannot measure active delegation.
4. Report missed human decisions, unjustified exclusions, lost exceptions, verified outcomes, Host tokens
   including rereads, total agent effort and elapsed time on matched tasks. State the comparison criteria
   before measuring. Keep budgets agreed for another trial local to that trial.

Recommend retaining direct dispatch, using synthesis only or pursuing active coordination under specific
conditions. Identify missing evidence and any contract revisions required before adoption. An existing
depth limit alone cannot establish that coordination has no value. This request authorizes no new role,
deeper execution, change of decision authority or change to Adaptive or explicit `/orchestrate` behavior.

## Rationale

At `667792251`, the accepted Scout trial excludes an additional coordinator because it would exceed the
current limit (`docs/work/proposals/PROP-planning-scouts/materials/20261226-planning-scouts-trial.md:24`).
That explains the trial boundary and leaves the design question open. Compare the rationale in
`ADR-spec-worktree-orchestrator` §4 with `CAP-DLV-delivery-roles` §4.1 and
`ARCH-04-delivery-strategy` §5. Use the distinction tested by `PROP-decision-scope-in-planning`
when reviewing recommendations, including a recommendation to keep the current arrangement.
