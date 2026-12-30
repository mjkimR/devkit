# Coordinated review

The agent running `kit-orchestrate` alone controls dispatch, sequencing and the final decision.
If assigned a question, return the answer to that coordinator without delegating again.

## Prepare the assignments

1. Give each `scout` one read-only question, the cases to trace and permitted evidence sources.
   For local files, supply absolute paths.
   Ask the scout to stop at those sources and return cited observations, interpretations, contrary evidence
   and gaps, including inaccessible sources.
   For example, have one scout trace booking confirmation and another trace support recovery after a failed change.
2. If the user asks for alternatives or the review reaches a major design fork, ask `moonshot-designer` for a design.
   Use it for alternatives in `rethink`, `expand` and `full`.
   Skip independent design for `discover`, `validate` or `simplify` alone.
3. If a binding constraint is unknown, settle it before sending a brief that depends on it.

## Keep the design independent

Give `moonshot-designer` a self-contained brief with only the goal, success outcomes and constraints.
Exclude repository paths, code, rules, current designs, preferred answers and scout findings.
If `.devkit/managed/essential/moonshot.md` is available, follow it for one design call.
Otherwise set an extreme numeric or structural target and invite the designer to replace any unbound method.
Withhold the baseline and acceptance threshold unless they are binding constraints.
Before dispatch, reserve time within budget for someone other than the designer to test the riskiest assumption.
If blocked, report the hypothesis as untested.
Extract reusable mechanisms even on failure.

> A student wants to move a confirmed class booking to another time.
> Aim for zero cases where a student must contact support to complete the change.
> Success means the student knows which time is confirmed and support can verify the result.
> If another person takes the last available place, the original booking must remain valid.
> The interaction and service contract may change.

## Dispatch and check assumptions

1. If a role is unavailable, use another available subagent with the same brief and report the replacement and any
   coverage or isolation it lacks.
   If none is available and the assignment permits solo ideation, label any local idea as the coordinator's own.
   Otherwise mark the missing comparison incomplete.
2. When supported, use a fresh context without inherited conversation for each assignment.
   If the host cannot isolate context, report that limit and avoid claiming independence.
   As soon as the goal and constraints are clear, launch independent investigations and design in parallel.
3. Check each design's assumptions against scout evidence and binding constraints, even for raw ideas.
   Mark unsupported assumptions as unknowns.

## When the route evaluates designs

1. Reject options that violate a constraint.
2. Compare the available options on the same cases, including doing nothing, an incremental change
   and an ambitious alternative when available.
3. Explain which evidence changes the ranking or which test would settle it.
   Treat each design as a proposal until the evidence supports a recommendation.
