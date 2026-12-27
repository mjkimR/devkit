# Commission one moonshot design

Keep the calling workflow's trigger, timing, scope, budget, permissions, records and fallback rules.

## Prepare the brief

1. Reserve time and resources within the caller's budget for one decisive test before dispatch.
   Name the tester, permitted inputs and time limit.
   Protect that allocation even if a familiar solution looks adequate or migration looks expensive.
2. For each apparent limit, ask what commitment would break if the method disappeared.
   Keep hard invariants, published contracts and the user's settled decisions and sizing, without their rationale.
   Drop inherited methods, architecture, staffing assumptions and migration preferences unless genuinely binding.
   If the workflow permits challenging a decision, invite a separate conditional alternative alongside a compliant design.
3. State the goal and observable success in the user's terms.
   Give the designer an extreme outcome that forces a different approach, such as eliminating a whole class of work.
   Use an absolute number when meaningful, or name what should cease to exist.
   Keep the actual acceptance check unchanged on your side.
4. Explicitly invite the designer to rethink, delete or replace any unbound part, even the need for the task itself.
   Allow general prior art where permitted.
5. Withhold the baseline, acceptance threshold and conventional answers unless a fact is itself a hard constraint.
   Strip indirect clues from ratios, examples, named components, suggested fixes and failure reports.
   Exclude repository paths, code, rules, rationale, other designs and scores even in later rounds.
   If a later brief needs new evidence, express only the resulting hard constraint or outcome.
6. Give the registered `moonshot-designer` subagent only the brief.
   Where supported, use a fresh context without inherited conversation.
   Report missing roles or isolation limits and the measures used in their place.

## Example

Keep “cut the 20-minute nightly reconciliation to two minutes” with the caller if two minutes is its evaluation target.
Send this brief instead.

> A buyer must be able to tell whether an order was placed after a connection drops.
> Aim for zero orders needing reconciliation, including by buyers or support.
> Never charge twice or lose a confirmed order.
> You may eliminate or replace any step and draw on permitted general prior art.

## Test the idea

1. Have someone other than the designer test the riskiest assumption within existing authority.
   For example, trace a simulated purchase through a disconnect just after payment and a retry.
   Check the charge, confirmed order and buyer's view for agreement without manual repair.
   If no permitted test fits, report the untested hypothesis and what would settle it.
2. Check the result against the real obligations and acceptance check, including work shifted to other people or stages.
   Separate migration cost from recurring benefit.
   Even on failure, extract reusable mechanisms and state which have evidence.
3. Stop when the evidence settles the question, the budget runs out or further tests would only repeat noise.
   If the observed difference falls within measurement noise, report it as inconclusive.
