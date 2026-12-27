---
name: moonshot
description: Compare competing fixes or designs and test a radical alternative. Use only when the user explicitly invokes /moonshot with or without a task.
---

# Moonshot

Run only when the user explicitly invokes this skill.
Use the text after `/moonshot` as the task. With no argument, use the current task.
If neither identifies a problem, ask for the problem.
Keep parent and workflow limits, permissions, checks and approvals. Invocation alone grants no write or publication authority.

## Coordinate the competition

On every run read the [orchestration stance](orchestration.md) and the [design brief and test procedure](references/core.md)
relative to this file. Apply the stance to delegation, parallel launch, disjoint writes and evidence returns.
Use the competition below as the method. Read a pattern only for a separate coordination decision or when requested.

Where general guidance conflicts, Moonshot takes precedence for roles, briefs, resource allocation, probes, scoring and stopping.
Run one competition with one coordinator even if the user also invokes `/orchestrate`.
Keep the comparison and final decision with the coordinator.
Independent scoring is required even after delegating the attempts.

## 1. Fix the comparison

1. Record the acceptance threshold, hard constraints and a reproducible check with fixed inputs and conditions.
   For a judgment call, use a rubric with observable pass criteria and ranked trade-offs.
   For example, require a buyer to resolve a dropped connection without a duplicate charge, then prefer fewer manual steps.
2. Run the check or score the starting case once. Record the baseline and what counts as measurement noise.
   If evidence is missing, mark it unknown and limit conclusions to what the rubric supports.
3. Set a separate extreme numeric or structural goal using the design procedure.
   Keep the check, inputs, quality requirements and rubric fixed across rounds.

## 2. Reserve resources

1. Default to two independent orthodox attempts and one moonshot in parallel for up to two rounds.
   Reserve one separate probe of the moonshot per round, for four assignments per round.
   For explicitly deeper exploration, run two orthodox attempts and two independent moonshot designers in parallel
   with one probe per designer, six assignments per round for up to three rounds.
   Give the designers different challenges, such as eliminating a step and changing the representation.
2. Honor explicit budgets and tighter host or workflow limits.
   Where selectable, use the strongest reasoning that fits the budget.
   Fill available slots with ready work. Queue excess work without cutting attempts or probes for a concurrency limit.
   Start a designer in the first batch so its probe can start early.
   If the total budget is tighter, reduce breadth and rounds while protecting a probe per designer and independent scoring.
   If requested leads would displace an attempt or probe, dispatch directly and report the limit.
3. State the roles, concurrency, round and assignment caps, time limits, probe allocation and isolation before dispatch.
   Proceed within authority without routine confirmation.
4. For design-only work or without edit permission, test assumptions read-only against rubric cases or counterexamples.
   For authorized edits, isolate each attempt in its own temporary directory with only the inputs it needs.
   If safe isolation is unavailable, stay read-only and disclose the limitation.
5. Use registered roles in fresh contexts without inherited conversation where supported.
   Report any missing role, cause, lost coverage and limits on isolation. Stop the affected delegation without substitution.
   If either side lacks a tested attempt, report partial findings without claiming a comparison or winner.
   If both sides have evidence, compare only tested attempts and name any gaps.

## 3. Run a round

1. Use `scout` for read-only evidence or `implementer` for an authorized scratch change.
   Give each evidence worker its question, sources, absolute path boundaries where applicable, allowed actions,
   check and stopping budget. Require evidence, changes, failed assumptions and reusable findings.
   Forbid changes to the evaluation or live workspace.
2. Give each orthodox worker the baseline, acceptance check and a distinct hypothesis.
   For example, test eliminating duplicate requests and reducing the cost of each request independently.
3. In parallel give each `moonshot-designer` only the design brief from the linked procedure, even in later rounds.
   Invite the designer to eliminate the task or replace any unbound method.
   Withhold the baseline, thresholds and competing answers unless binding, even when a pattern calls for shared inputs.
   Keep the designer advisory and free of repository work, evaluation and edits.
4. As each design arrives, assign a separate `scout` or `implementer` under the same permission rules
   to test its riskiest assumption. Run every reserved probe before declaring an orthodox win.
   If blocked, record the reason and the untested hypothesis. Never count it as a loss.
5. Stop stalled attempts and work that only repeats noise.

## 4. Score and finish

1. Inspect each candidate for regressions, hidden costs and weakened checks.
   Independently rerun the identical check or apply the same rubric yourself, including to any combined candidate.
   Exclude unverified claims from selection. Judge the moonshot by actual acceptance, even if it misses the extreme goal.
2. Show a compact scoreboard per round with baseline, each attempt, result and delta, evidence limits,
   reusable discoveries and your recommendation.
3. Stop on verified success. Rank passing results by the fixed criteria, breaking ties within noise by lower risk
   then lower cost. If still tied, report the tie without applying a change.
4. If no candidate passes, stop at the cap or when no new evidence is within reach.
   Otherwise continue directly with fresh hypotheses. Give promising mechanisms from failed designs to orthodox
   workers for stabilization and keep the designer's goal extreme.
5. Apply only an independently verified winner when authorized and free of conflicts with live changes.
   Without authority or on a conflict, leave the winner as a recommendation.
   After applying, rerun the locked check and required project checks in place. If verification fails, report it and
   undo only your own application where safe.
6. On every exit close the workers and remove only scratch material created for this run within your authority.
   Report what changed, final verification, why the run stopped and any cleanup left.
