# Coordinated review

Keep one coordinator.
If assigned a review question, return the answer to the coordinator without starting another round of delegation.
Leave dispatch, sequencing and the final decision with the agent running `orchestrate`.

## Split the questions

1. Give each `scout` one read-only question, its permitted evidence sources and the cases to trace.
   Ask for observations with citations, interpretations, contrary evidence and gaps.
   For example, trace when a booking becomes final in one investigation and how support recovers a failed change in another.
2. If the user asks for alternatives or the review reaches a major design fork, request a `moonshot` design.
   Use this for the alternatives in `rethink`, `expand` and `full`.
   Skip independent design for discovery, validation or simplification alone.
3. As soon as the goal and constraints are clear, launch independent investigations and design in parallel.
   If a binding constraint is unknown, settle it before sending a brief that depends on it.

## Keep the design independent

Use a fresh context without inherited conversation when supported.
If the host cannot isolate context, report that limit and avoid claiming independence.
Give `moonshot` only the goal, success outcomes and constraints.
Exclude repository paths, code, rules, current designs, preferred answers and scout findings.
Use a self-contained brief like this one.

> A student wants to move a confirmed class booking to another time.
> Success means the student knows which time is confirmed and support can verify the result.
> If another person takes the last available place, the original booking must remain valid.
> The interaction and service contract may change.

## Compare the results

1. If a required role is unavailable, stop that delegation and report the missing role and coverage.
   Never substitute another subagent type.
   If the assignment permits solo ideation, label any local idea as the coordinator's own.
   Otherwise mark the missing comparison incomplete.
2. Check each design's assumptions against scout evidence and the binding constraints.
   Mark unsupported assumptions as unknowns and reject options that violate a constraint.
3. Compare only available options against the same cases.
   Include doing nothing, an incremental change and the ambitious alternative when available.
   Explain which evidence changes the ranking or which test would settle it.
   Treat the design as a proposal until the evidence supports a recommendation.
