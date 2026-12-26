---
id: PROP-planning-scouts
title: Delegate decision discovery during Planning
summary: "Test whether guided Scouts can find governing decisions and exceptions during Planning while reducing Host context and preserving correct, timely delivery."
status: reviewing
created_at: 2026-12-26
target_area: behavior/capabilities/delivery/
priority: high
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-decision-discovery
boundaries:
  owns:
    - docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    - docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/
    - packages/devkit-development/tests/integration/bundles/
  excludes:
    - bundles/devkit-essential/
    - packages/devkit-development/src/devkit_adaptive/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-planning-scouts] Delegate decision discovery during Planning

**Purpose.** The Host and planner can delegate document discovery to fast, inexpensive Scouts when that saves Host context.
Planning must still find the decisions that change the work.
Savings count only when developers apply those decisions correctly within an agreed time budget.

## 1. Background & Hypothesis

For a meaningful choice, SDD requires the Host to establish settled decisions before briefing even a support role.
Asking a Scout to discover those same decisions can duplicate the search.
See `CAP-HARN-agent-guidance#decisions-before-choices`
(`docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md:145`) and `ADR-decision-context` §4
(`docs/decisions/records/2026-12/20261226-decision-context.md:68`).

A Scout asked which permitted action a change would prevent may expose exceptions early enough to save Host rereads.

## 2. Technical Spike Questions

- **Q1** Can a Scout add enough value after the required lookup, or does Planning need a narrow exception
  for read-only discovery before the Host finishes it?
- **Q2** Which exceptions should Scouts anticipate? When does checking a disputed clause cost less than another search?
- **Q3** When findings overlap, does a specialist reduce Host rereads enough to justify another round of delegation?

## 3. Proposed Design & Impact

Compare ordinary Planning with a guided Scout on matched tasks. Give each Scout one bounded question.
Run independent lookups in parallel where permitted. Use no embeddings, even after a miss.

**Example brief excerpt**

> **Purpose** — Preserve permitted assignments while testing a common brief for every workflow.
>
> **Do not re-ask** — Adaptive leaves orchestration to the Host at the cost of uniformity.
> Wording stays open (`ADR-adaptive-host-discretion` §4,
> `docs/decisions/records/2026-12/20261224-adaptive-host-discretion.md:37`).
>
> Which assignment would mandatory rationale and source documents invalidate? Check SDD and Adaptive, including role exceptions.

**Scout finding excerpt**

> `CAP-DLV-proposal-planning#moonshot-brief` (`docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md:312`)
> limits Planning’s `moonshot` brief to goals, outcomes, hard invariants and settled user constraints including sizing.
> A common brief would violate that limit if it included rationale or source documents.
> Explicit `/orchestrate` remains unchecked.

Use findings to narrow reading. Before deciding or briefing substantive work, the Host verifies decisive clauses
and closes gaps that could change the result. If one condition changes, the planner may reuse an available Scout.
Otherwise send a fresh, scoped request. Ask only what changes and why.
For conflicting reports, check the disputed passage or commission an independent counterexample.

If overlapping findings still need reconciliation and nesting is authorized, compare the direct Scout
with a short-lived mid-tier specialist coordinating leaf Scouts.
At the depth limit the planner reconciles sibling reports. Without nesting, use direct Host dispatch where allowed.
Report missing required isolation. Keep authority with the Host.

## 4. Acceptance Criteria

### [AC-01] Preserve permitted assignments

Given the common brief, when a fresh developer edits it, independent review verifies both the
`moonshot` exception and Adaptive discretion. A later check rejecting every brief without source documents
must trigger a review finding.

### [AC-02] Reduce Host context within the agreed time budget

Given the same tasks and a time budget agreed against ordinary Planning before trial, compare missed
decisions and exceptions, wrong applications, verified edits, total agent effort and elapsed time from request
through verification. Require correct results, passing checks and fewer Host tokens including follow-ups
and rereads within budget. Additional Scout tokens are acceptable.

## 5. Non-Goals

**Scope Excluded** — Agent lifecycle infrastructure, model selection, lookup algorithms, handoff formats and changes to
decision authority, SDD depth or effort, explicit `/orchestrate` lead requirements or Adaptive discretion.

## 6. Lifecycle & Retirement Criteria

End Scout and specialist reuse when Planning ends. Development proceeds without live discovery agents.
On acceptance, hand off the selected approach and blueprint to a spec. On rejection, retain useful evidence
and retire the draft without changing guidance.
