---
reconcile_id: REC-proposal-outcome-scenario
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
formal_docs:
  design: "none: The proposal body converter still carries acceptance text and IDs unchanged."
  domain: "none: The two instructions change no actor, request owner or workflow state."
  operations: "none: The same question round and findings carry any gap. No new failure code or recovery procedure."
---

# Reconciliation of `SPEC-proposal-outcome-scenario`

Both drafts in `PROP-proposal-outcome-scenario-target` now use their existing rule IDs.
Neither target has an outstanding planned replacement for these rules.

- `CAP-DLV-proposal-planning#purpose-compared-before-the-turn-ends` owns the comparison.
  Planning step 3 at `a5906e10f` traces an existing scenario before the question round.
  Step 5 still checks every effort. The purpose guidance test covers both points.
- `CAP-DLV-delivery-roles#purpose-challenge` owns the independent check.
  Challenger item 7 at the same revision removes unavailable inputs and credits only the protection
  a refusal shows. The role contract test pins these instructions to the purpose question.
  The worked examples in `PLAN-proposal-outcome-scenario` §6 check what follows in each case.

`UC-plan-and-hand-off-a-proposal` keeps the same actor goal and steps. The body comparison
against `CAP-DLV-proposal-handoff` §4.2 preserved all three IDs and scenarios. Nothing alters
the ownership states in `INV-request-ownership`, the read-only reviewer boundary in
`ARCH-04-1-ecosystem-boundaries`, or who handles findings and changed purposes.
Changing the working-context runtime was excluded from the outset. No deferred deliverable.
