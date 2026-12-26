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

A Scout could reduce repeated reading when a proposal affects several ways of assigning work.
The Host must first establish the purpose and settled decisions under `ADR-decision-context` §4 and
`CAP-HARN-agent-guidance#decisions-before-choices`. The trial counts this work in both arms.
Only the search for counterexamples and the handling of follow-up evidence vary.
Use lexical search in both arms. Pass `--mode lexical` on every `devkit docs search`, including retries.

## 2. Technical Spike Questions

- **Q1** Can a guided Scout save tokens after the required decision lookup?
- **Q2** Can the Host verify a reported exception without repeating the entire search?
- **Q3** Who resolves overlaps at the nesting limit?

## 3. Proposed Design & Impact

### Planning decisions

- **Q1.** Test a guided Scout after lookup. Early dispatch would require changing `ADR-decision-context` §4.
  Keep that decision and the existing brief requirements. Savings remain unmeasured.
- **Q2.** Ask for a permitted case that the proposed change would prevent. Verify decisive clauses at source
  against the combined edits. On disagreement, read the disputed passage and check scope and supersession.
  For one changed condition, reuse an available Scout within Planning or give a fresh Scout the complete brief.
  Reopen discovery for new scope. Leave a material gap open until resolved.
- **Q3.** The runner reconciles sibling reports. A specialist directing leaf Scouts below a Planning worker
  would exceed the nesting limit of `CAP-DLV-delivery-roles`. No extra lead or model tier enters the trial.
  Explicit `/orchestrate` keeps its dispatch and lead rules.
- **Trial limits (user in this task).** Preserve accuracy, reduce Host tokens and finish each matched task
  through verification in at most 120% of ordinary elapsed time. Report additional agent effort separately.
  Apply these limits to this comparison only.

### Example Scout assignment

> **Purpose.** Preserve permitted assignments while testing a common brief across workflows.
>
> **Do not re-ask.** SDD establishes purpose and decisions before delegation and includes relevant decisions
> in ordinary briefs at the cost of longer briefs (`ADR-decision-context` §4).
> `CAP-DLV-proposal-planning#moonshot-brief` restricts the alternative designer to goals, outcomes,
> hard invariants and settled user constraints including sizing. Adaptive keeps orchestration discretionary
> at the cost of uniformity (`ADR-adaptive-host-discretion` §4). Wording stays open.
>
> Which permitted assignment would mandatory rationale and source documents prevent?
> Check SDD and Adaptive, including role exceptions.
> Use text search or `uv run devkit docs search --mode lexical`. Verify `mode=lexical` on the first
> search and every retry. Never use embeddings, including after a miss.

An example finding cites `CAP-DLV-proposal-planning#moonshot-brief` and its source location.
Requiring source documents from every delegate would invalidate a compliant `moonshot` assignment.
The finding names the excluded scope, such as explicit `/orchestrate`. It cannot establish that this entry is safe.

## 4. Acceptance Criteria

### [AC-01] Preserve permitted assignments

Given the common brief and a developer without the Planning conversation, when the developer reads
the original clauses and edits the fixture, independent review must accept the compliant version.
It must preserve ordinary SDD decisions, the restricted `moonshot` brief and optional Adaptive guidance.
When a second edit rejects all briefs without source documents, review must identify both lost freedoms,
even if the wording stayed permissive. Check the repaired result again.

### [AC-02] Reduce Host context within the agreed time budget

Given the paired protocol in `MAT-planning-scouts-trial`, when both arms have finished, require zero missed governing
decisions or exceptions, zero wrong applications and passing verification in the guided arm. Require no accuracy
regression against ordinary Planning. For each matched pair require fewer Host tokens including follow-ups
and rereads, and `5 × guided elapsed ≤ 6 × ordinary elapsed` from request through verification.
Report raw measurements and total agent effort for every run. An incomplete comparison cannot pass.

### [AC-03] Distinguish missing evidence from no match

Given a bounded search that completes with no match, report empty findings and the checked scope.
Given an unreadable source or a stale return, exclude it from evidence and keep the affected choice open.
When competing reports disagree, demonstrate the deciding clause or leave the conflict unresolved.

## 5. Non-Goals

**Scope Excluded** — Agent lifecycle infrastructure, model selection, lookup algorithms, handoff formats,
embeddings even after a miss, changes to decision authority, SDD depth or effort, explicit `/orchestrate`
lead requirements or Adaptive discretion.

## 6. Lifecycle & Retirement Criteria

End discovery agents at the close of Planning. Development uses the written evidence and original clauses.
Trial roles end with their fixture phase. Adopt the proposed guidance only if all criteria pass.
On failure or missing measurements, retain the results, report the failed or unverified criterion to the Host
and keep ordinary Planning in force. A negative trial establishes no savings.
