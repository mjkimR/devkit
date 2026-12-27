---
name: moonshot
description: Explore a radical alternative through experiments and compare it with conventional fixes or designs. Use only when the user explicitly invokes /moonshot with or without a task.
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
2. Before locking the evaluation, try to improve the score without improving the outcome.
   Check for skipped work, weaker quality, mocked dependencies and costs shifted to another stage.
   For example, time completion as well as acknowledgement to catch work deferred past the response.
   Close loopholes or state which conclusions they prevent. Never select a winner on an unreliable comparison.
3. Run the check or score the starting case once. Record the baseline and what counts as measurement noise.
   If evidence is missing, mark it unknown and limit conclusions to what the rubric supports.
4. Set a separate extreme numeric or structural goal using the design procedure.
   Keep the check, inputs, quality requirements and rubric fixed across rounds.

## 2. Reserve resources

1. Default to two independent orthodox attempts and one moonshot in parallel for up to two rounds.
   Reserve one separate probe of the moonshot per round, for four assignments per round.
   Carry a viable idea through to a candidate in the same assignment. Budget for revisions and independent scoring.
   For explicitly deeper exploration, run two orthodox attempts and two independent moonshot designers in parallel
   with one probe per designer, six assignments per round for up to three rounds.
   Give the designers different challenges, such as eliminating a step and changing the representation.
2. Honor explicit budgets and tighter host or workflow limits.
   Where selectable, use the strongest reasoning that fits the budget for design and implementation.
   Never downgrade a track because success looks unlikely.
   Fill available slots with ready work. Queue excess work without cutting attempts or probes for a concurrency limit.
   Start a designer in the first batch so its probe can start early.
   If the total budget is tighter, reduce breadth and rounds while protecting a probe per designer and independent scoring.
   If requested leads would displace an attempt or probe, dispatch directly and report the limit.
3. Label each attempt by round and track. State the roles, reasoning level if known, concurrency,
   round and assignment caps, time limits, experiment allocation and isolation before dispatch.
   Proceed within authority without routine confirmation.
4. For design-only work or without edit permission, test assumptions read-only against rubric cases or counterexamples.
   For authorized edits, run each attempt in its own temporary directory with only the inputs it needs.
   Use a full checkout only for a small project whose build requires it.
   If safe isolation is unavailable, stay read-only and disclose the limitation.
5. Use registered roles in fresh contexts without inherited conversation where supported.
   Report any missing role, cause, lost coverage and limits on isolation. Stop the affected delegation without substitution.
   If either side lacks a tested attempt, report partial findings without claiming a comparison or winner.
   If both sides have tested attempts, compare those attempts and name any gaps.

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
4. For each designer, select one promising compliant design. Keep other ideas for later hypotheses.
   Assign a separate `scout` or `implementer` under the same permission rules as soon as the design arrives.
   Give the worker the design, extreme goal, hard constraints and proposed test.
   Pass on the exploratory instructions from “Test the idea”, including the stop and return rules.
   Test the riskiest assumption first. Follow a viable result through implementation, measurement and revision,
   or through counterexamples and a revised plan for read-only work. A successful probe alone is partial evidence.
   Run every reserved probe and finish its bounded exploration before declaring an orthodox win.
   If blocked, record the reason and the untested hypothesis. Never count it as a loss.
5. If a track stalls, close only that track and continue the others. Account for each assignment before ranking.
   Count a complete evaluation or a verified refutation as a tested attempt. Only a complete candidate can win.

## 4. Score and finish

1. Inspect each candidate and its diff for regressions, hidden costs and weakened checks.
   Verify reported refutations against the evidence. Separate assumption tests from full evaluations.
   Independently rerun the identical check or apply the same rubric yourself, including to any combined candidate.
   Exclude unverified claims from selection. Judge the moonshot by actual acceptance, even if it misses the extreme goal.
   A read-only plan can win a design comparison only. Never report it as a working fix.
2. Show a compact scoreboard per round with baseline, each attempt, result and delta, evidence limits,
   reusable discoveries and your recommendation.
3. Once both sides have tested attempts and the round is accounted for, stop on verified success.
   Rank passing results by the fixed criteria, breaking ties within noise by lower risk
   then lower cost. If still tied, report the tie without applying a change.
4. If no result qualifies, stop at the cap or when no new evidence is within reach.
   At the cap, if a specific experiment could change the outcome, offer its cost and ask once whether to extend or stop.
   Leave unmet criteria explicit and apply nothing. Require a new budget before expanding the search.
   Within the cap, continue directly with fresh hypotheses while new evidence is within reach.
   Give promising mechanisms from failed designs to orthodox workers for stabilization and keep the designer's goal extreme.
5. Apply only an independently verified winner when authorized and free of conflicts with live changes.
   Without authority or on a conflict, leave the winner as a recommendation.
   After applying, rerun the locked check and required project checks in place. If verification fails, report it and
   undo only your own application where safe.
6. Before cleanup, capture verified partial gains, failed approaches and reproduction steps in the report.
   Preserve a useful patch or plan within authority if the result would otherwise disappear.
   On every exit close the workers and remove only scratch material created for this run within your authority.
   Report what changed, final verification, why the run stopped and any cleanup left.
