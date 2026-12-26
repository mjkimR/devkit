---
id: PROP-decision-scope-in-planning
title: "Distinguish protected decisions from current design choices"
summary: "Keep Planning from dismissing useful alternatives on the strength of a current rule alone, and carry the distinction through handoff and review."
status: reviewing
workflow: sdd-proposal
created_at: 2026-12-26
milestone: MS-decision-discovery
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
