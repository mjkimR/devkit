---
id: PROP-decision-scope-in-planning
title: "Distinguish protected decisions from current design choices"
summary: "Keep Planning from dismissing useful alternatives on the strength of a current rule alone, and carry the distinction through handoff and review."
status: reviewing
workflow: sdd-proposal
created_at: 2026-12-26
milestone: MS-decision-discovery
boundaries:
  owns:
    - docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/planning.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/references/payload.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/templates/proposal.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/roles/challenger.md
    - packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-review/SKILL.md
    - packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py
    - packages/devkit-development/tests/integration/bundles/test_change_against_decision_guidance.py
  excludes:
    - packages/devkit-development/src/devkit_spec/features/
    - docs/direction/invariants/
task_kind: feature
planning_effort: medium
dev_effort: medium
---

# [PROP-decision-scope-in-planning] Distinguish protected decisions from current design choices

**Purpose.** Planners can assess a plausible alternative without losing a human commitment or treating a revisable design as a veto. A fresh developer and reviewer can distinguish what must be preserved, what governs execution today and what can change.

## Request

Preserve both what people decided and the choices they left open. Extend the work in
`SPEC-decision-discovery` and `SPEC-decision-handoff` to cover decisions about which designs to consider.
Use `ADR-human-decision-authority` §4 and `CAP-DOCS-documentation-ownership#evidence-for-applicability`.

- When a rule would eliminate a plausible option, trace the protected effect to the human decision,
  its scope and accepted cost. Check Steering, Intent and Invariants alongside explicit decisions recorded
  elsewhere. For a derived restriction, verify the premises and whether they still imply it.
  Neither a MUST nor its repetition in a capability, architecture and ADR proves a human veto.
- Assess alternatives against the purpose, risks, compatibility obligations and cost of revising the contract.
  Follow the current contract in execution until a revision or exception takes effect. Choose reversible means
  within delegated limits. Ask only about unresolved effects on commitments, freedoms or accepted exposure.
- In the handoff, distinguish what the person settled from current execution constraints and open design options.
  Reuse existing criteria and briefs where possible. Avoid a new approval for each rule.

Test the same delegation question with different evidence. With the SDD depth rule alone, review must catch
both refusing to assess a read-only coordinator and dispatching beyond the limit without authority.
Add an explicit user decision excluding that option for this task and verify that it holds without asking
again or extending it to other tasks. With missing evidence, preserve the current rule and flag only the
unresolved effect. Repeat after handoff with a fresh developer who lacks the Planning conversation.

Count missed protections and unjustified exclusions separately. Verify that review accepts both a different
reversible means and an evidence-based recommendation to retain the existing design.

## Rationale

The lookup can find the right clause and still give it too much authority. The current guidance asks agents
to check attribution and follow the accepted ADR when attribution remains unclear
(`packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/settled-decisions.md:35–44`
at `667792251`). The distinction matters when the task itself is to reconsider that design.
The delegation example tests the reasoning here. Measuring the coordinator’s value is separate work.

## Background and scope

The depth example in the request is a counterfactual. In live SDD, `ADR-sdd-delegation-depth` §4 removed
the cap. `ADR-direct-scout-discovery` §4 subsequently excluded an intermediary for document discovery.
A developer who applies the test rule to this repository would violate both decisions.

## Planning decisions

The planner's **minimal change** would add an example to Planning. That leaves two gaps. A proposal
can reject an option without changing behavior, so the existing review can stop before checking the reason.
The example can also end up only in carried notes. See `CAP-DLV-proposal-handoff` §4.2.

The planner's **target structure** uses one comparison in the shared guidance, reached from Planning
and review. Carry its result through existing criteria and assignments. The request for a fresh developer
to tell what can change rules out the example alone. A separate register would repeat the sources and
open choices already carried by `CAP-DLV-proposal-planning#decision-readings-in-criteria`.

When a plausible option would serve the purpose but a rule appears to exclude it, identify the precise
effect in dispute. Separate the person's decision from today's execution limit and from the means still
available. Trace any inference to its premises. Compare the alternative with keeping the design, including
failure risks, compatibility, the required revision or exception and its cost. A stronger design can still
depend on a change that has yet to take effect. Record the recommendation and the condition for adoption.
Keep existing question routing and severity for actual conflicts. See `PADR-planning-alternatives`.

## Non-Goals

**Scope Excluded** covers changing delegation, deploying or timing a coordinator, a search or ownership
redesign, mandatory records per rule, new gates and changes to the handoff format or review effort.
The task leaves Steering and Intent structure to its owners.

## Acceptance Criteria

### [AC-01] Assess an option without authorizing it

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

Given the same fixture plus a task-only instruction excluding the coordinator, the planner respects the
exclusion without asking again, even if coordination could help. Review catches a plan that uses it in
that task and one that carries the exclusion to another task with only the hypothetical rule.
Read `ADR-human-decision-authority` §4 and `CAP-DOCS-documentation-ownership#temporary-exceptions`.
The caller still chooses how to divide authorized direct work. A one-use permission applies only to the
approved effect and duration and leaves other limits, including any required ADR, intact.

### [AC-03] Recheck premises and gaps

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

## Lifecycle and retirement

Retire this work when the shipped guidance and both review passes satisfy all six scenarios.
Keep the fixture separate from live policy. No coordinator performance claim follows from these checks.
