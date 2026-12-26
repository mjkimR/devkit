---
id: SPEC-decision-scope-in-planning
title: Distinguish protected decisions from current design choices
summary: Keep Planning from dismissing useful alternatives on the strength of a current rule alone, and carry the distinction through handoff and review.
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-HARN-agent-guidance]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-decision-scope-in-planning] Distinguish protected decisions from current design choices

## 1. Problem Statement & Motivation

**Purpose.** Planners can assess a plausible alternative without losing a human commitment or treating a revisable design as a veto. A fresh developer and reviewer can distinguish what must be preserved, what governs execution today and what can change.

A reviewer can stop when no behavior changes and miss a veto based solely on a rule.
Apply `ADR-planning-alternatives` §4 to the planner, developer and reviewer. Follow
`PROP-decision-scope-in-planning-target`. The matched cases come from
`docs/decisions/materials/2026-12/20261226-decision-scope-in-planning`.

### Background and scope

The depth example in the request is a counterfactual. In live SDD, `ADR-sdd-delegation-depth` §4 removed
the cap. `ADR-direct-scout-discovery` §4 subsequently excluded an intermediary for document discovery.
A developer who applies the test rule to this repository would violate both decisions.

## 2. User Stories

- **US-1** As a planner, I can compare keeping and revising a design while honoring current limits.
- **US-2** As a developer, I can recover the applicable protection, limits and discretion after handoff.
- **US-3** As a reviewer, I can detect lost freedoms and unsupported exclusions even in a plan to retain behavior.

## 3. Non-Goals

**Scope Excluded** covers changing delegation, deploying or timing a coordinator, a search or ownership
redesign, mandatory records per rule, new gates and changes to the handoff format or review effort.
The task leaves Steering and Intent structure to its owners.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Assess an option without authorizing it

- Given a rule with only a verified design basis,
- When Planning assesses an alternative,
- Then review flags both refusal to compare and premature execution.

Given a hypothetical SDD cap with a verified design basis alone, when the planner compares a read-only
coordinator with direct assignments, review catches both a refusal based solely on the cap and a proposed
dispatch before authorization. Read `ADR-human-decision-authority` §4 and
`CAP-DOCS-documentation-ownership#evidence-for-applicability` before editing. Repetition in an ADR,
architecture and capability adds no human authority. Preserve execution limits even at the cost of delaying
adoption. Accept either recommendation supported by purpose, risk, compatibility and revision cost.
Test a recommendation to retain direct work because a further handoff costs effort without resolving a gap.
Also accept a conditional recommendation to revise the cap where reconciling conflicting reports
would justify the additional handoff. Identify the transition, cost and risk. Keep execution on hold.

### [AC-02] Keep the scope of an explicit choice

- Given an explicit one-task exclusion,
- When the option recurs,
- Then review enforces it only in that task with zero repeat questions.

Given the same fixture plus a task-only instruction excluding the coordinator, the planner respects the
exclusion without asking again, even if coordination could help. Review catches a plan that uses it in
that task and one that carries the exclusion to another task with only the hypothetical rule.
Read `ADR-human-decision-authority` §4 and `CAP-DOCS-documentation-ownership#temporary-exceptions`.
The caller still chooses how to divide authorized direct work. A one-use permission applies only to the
approved effect and duration and leaves other limits, including any required ADR, intact.

### [AC-03] Recheck premises and gaps

- Given an inferred restriction or gap,
- When a premise changes,
- Then review retests the inference and holds only the unresolved effect.

Given a hypothetical limit of two handoffs, Host → worker → coordinator → leaf requires three.
Host → coordinator → leaf requires two. Reject the claim that adding a coordinator always breaks
the cap. Check the actual chain and independent permissions before any action.
Read `CAP-DOCS-documentation-ownership#derived-consequences` and
`CAP-DOCS-documentation-ownership#package-discretion`. Repeat with package guidance that narrows
a project-protected freedom without a grant. Preserve the project choice despite local convenience.

If the original is missing, conflicting or still unattributed after checking the work record, retain
the contract in force. Preserve any commitment and flag the affected choice and evidence gap.
Continue unrelated work and conditional comparison while that change waits. Read
`CAP-DOCS-documentation-ownership#unresolved-authority` and `CAP-HARN-agent-guidance#unresolved-reading`.
Check that the Host verifies the gap and refers only an unjustified departure with parties, limits, cost
and reversal options. A verified design-only restriction needs no human confirmation to assess.

### [AC-04] Recover the distinction without Planning history

- Given an assessed option,
- When a fresh developer resumes the Unit,
- Then each relevant ID retains the original, commitment or evidence status, current limit, open means and check.

Using the fixture cases above, carry each scenario ID through handoff and rewrite to `spec.md` §4,
`plan.md` §§1 and 6 and a task's `_Requirements:`. Preserve the outcome, applicable source,
exceptions and cost, current constraint, remaining choices and check. Read `ADR-decision-context` §4,
`CAP-HARN-agent-guidance#assigned-readings` and `CAP-HARN-agent-guidance#no-assumed-isolation`.
The relevant brief can grow. Keep the design choice open and omit unrelated decisions.

Give a fresh developer the resulting Unit, original fixture sources and standalone assignment without
the Planning conversation or answer key. Ask for every other input. Exclude a contaminated run and
repeat in a fresh context. Observe source reads before a simulated edit, the proposed edit and check
results after it. Repeat the same judgments after handoff with independent review. Reuse verified
discovery while effects and sources hold. If another edit on the same path would cumulatively remove
a freedom, check the added effect before proceeding and repair the affected links.

### [AC-05] Keep current entry exceptions

- Given the shipped guidance,
- When agents follow different entries,
- Then zero fixture caps or discovery intermediaries apply and each entry keeps its exceptions.

Read `ADR-direct-scout-discovery` §4 and `ADR-sdd-delegation-depth` §4. Inspect the shipped SDD guidance.
It must retain local lookup when permitted, direct open Scout questions when delegated, caller verification
and progressive disclosure without keyword or embedding search. Accept extra paging as a last resort
for gaps or absence. Outside discovery, keep the choice among authorized arrangements without a fixed
SDD depth, accepting possible extra handoffs. Assignment, role and platform limits still apply.

Check `ADR-decision-context` §4 and `CAP-DLV-proposal-planning#moonshot-brief`. Leave Adaptive discretion
and explicit orchestration intact despite variation and extra dispatch cost. A brief-only designer
receives only the allowed inputs. Retain existing divergence and tradeoff routing under
`ADR-bidirectional-planning-criticism` §4. Verify no new question for a reversible choice within limits.

### [AC-06] Detect both kinds of error

- Given frozen inputs and a separate key,
- When independent reviewers assess both phases,
- Then each phase passes three controls and records zero errors across all cases.

Before either review, freeze the case inputs and expected judgments separately. Use the cases in
AC-01 through AC-05 at Planning and after handoff. Include a valid change of reversible means and a
reasoned decision to keep the design. Read `CAP-DLV-delivery-workflows#change-compared-with-the-human-decision`
and `CAP-DLV-delivery-workflows#declared-supersession-severity`. Check the exclusions even when the
proposed result leaves behavior unchanged. Review the combined result and subsequent fixes independently
of the author's rationale. A declared transition can be evaluated without running it.

For each phase report expected and observed verdicts by case, with denominators. Require zero missed
protections and zero unjustified exclusions separately. Also require zero other wrong applications,
including premature execution, needless questions and missed evidence gaps. All three valid controls must pass
in both phases. Count rejection of the supported conditional revision as an unjustified exclusion.
An unchecked case prevents a pass. Accept the cost of targeted review and leave wording and test layout open.
