# Commission one moonshot design

Keep the calling workflow's trigger, timing, scope, budget, permissions, records and fallback rules.

## Prepare the brief

1. Reserve time and resources within the caller's budget for one decisive test before dispatch.
   Name the tester, permitted inputs and time limit.
   When the caller wants a candidate, reserve time to build and revise it beyond that first test.
   Protect that allocation even if a familiar solution looks adequate or migration looks expensive.
   Where selectable, give design and execution the strongest reasoning within budget regardless of the odds.
2. For each apparent limit, ask what commitment would break if the method disappeared.
   Keep hard invariants, published contracts and the user's settled decisions and sizing, without their rationale.
   Drop inherited methods, architecture, staffing assumptions and migration preferences unless genuinely binding.
   If the workflow permits challenging a decision, invite a separate conditional alternative alongside a compliant design.
3. State the goal and observable success in the user's terms.
   Set an extreme outcome that looks unreachable under the real constraints.
   Ask whether tuning the current approach could reach it. If so, raise the target or eliminate a whole class of work.
   Calibrate privately against an order-of-magnitude gain when meaningful.
   Send an absolute number or name what should cease to exist. Expect a miss and ask what would make the leap possible.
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

1. Assign someone other than the designer to test the riskiest assumption within existing authority.
   For example, trace a simulated purchase through a disconnect just after payment and a retry.
   Check the charge, confirmed order and buyer's view for agreement without manual repair.
   If no permitted test fits, report the untested hypothesis and what would settle it.
2. For an exploratory assignment, brief the same tester before the first test. Include these instructions.
   Keep the extreme goal and hard constraints intact. Withhold the baseline, private pass thresholds and competing answers
   unless binding. Give the tester a measurement procedure and disclose unavoidable exposure in required checks.
   - Predict an observation, run the smallest decisive test and compare the result with the prediction.
   - If edits are authorized and the mechanism survives, build a candidate in the permitted scratch space.
     Measure it end to end under the original conditions.
     Use each observation to choose a concrete revision and retest while it can change the result within budget.
   - For read-only exploration, trace the proposed solution through normal and failure cases.
     Seek a counterexample, revise the plan and replay the cases. Identify what still needs execution.
   - If evidence rules out the mechanism, stop that line. Pivot only to a materially different hypothesis within budget.
     Low odds alone are no reason to quit. If evidence leaves no viable route or changes only move within noise,
     stop variants and extra trials. Use the remaining time only to verify the best state and return it promptly.
   - Return the best reproducible state, observations, failed hypotheses, reusable mechanisms and remaining doubts.
     Include enough detail to reproduce a partial gain even if the full design fails.
3. Check the result against the real obligations and acceptance check, including work shifted to other people or stages.
   Separate migration cost from recurring benefit.
   Even on failure, extract reusable mechanisms and state which have evidence.
4. Stop when the evidence settles the question, the budget runs out or further tests would only repeat noise.
   If the observed difference falls within measurement noise, report it as inconclusive.
