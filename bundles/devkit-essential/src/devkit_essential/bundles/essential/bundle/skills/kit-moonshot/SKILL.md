---
name: kit-moonshot
description: Explores a radical alternative through experiments and compares it with conventional fixes or designs. Use only when the user explicitly invokes /kit-moonshot with or without a task.
---

# Moonshot

Run only when the user explicitly invokes this skill.
Use the text after `/kit-moonshot` as the task.
With no argument, use the current task.
If neither identifies a problem, ask for the problem.
Keep parent and workflow limits, permissions, checks and approvals.
Invocation alone grants no write or publication authority.

## Coordinate the competition

On every run read the [orchestration stance](orchestration.md) and the [design brief and test procedure](references/core.md)
relative to this file.
Apply the stance to delegation, parallel launch, disjoint writes and evidence returns.
Read a pattern from the stance only for a separate coordination decision or when requested.

Where general guidance conflicts, Moonshot takes precedence for roles, briefs, resource allocation, probes, scoring and stopping.
Run one competition with one coordinator even if the user also invokes `/kit-orchestrate`.
As coordinator, retain independent scoring and the final decision even when delegating attempts.

## 1. Fix the comparison

As coordinator, ground the baseline in just enough evidence for the comparison.
For an existing system, cite what it intends, what it implements and what you observed in use.
Distinguish observed problems from hypotheses and mark missing evidence unknown.
For example, if one stage already hands off references, check whether the next uses them before assuming it searches again.

1. Record the acceptance threshold, hard constraints and a reproducible check with fixed inputs and conditions.
   For measurements, fix which metrics rank passing results, in what order and which direction is better.
   For a judgment call, use a rubric with observable pass criteria and ranked trade-offs.
   For example, require a buyer to resolve a dropped connection without a duplicate charge, then prefer fewer manual steps.
2. Before locking the evaluation, try to improve the score without improving the outcome.
   Check for skipped work, weaker quality, mocked dependencies and costs shifted to another stage.
   For example, time completion as well as acknowledgement to catch work deferred past the response.
   Close loopholes or state which conclusions they prevent.
   Never select a winner on an unreliable comparison.
3. Before running the baseline, establish isolation for the entire comparison.
   For design-only work or without edit permission, test assumptions read-only against rubric cases or counterexamples.
   For authorized edits, give the baseline and each attempt separate temporary directories with only the inputs they need.
   Use a full checkout only for a small project whose build requires it.
   If safe isolation is unavailable, stay read-only and disclose the limitation.
4. Run the check or score the starting case once on the current path where available.
   If using a proxy, name what it omits and limit claims to the tested conditions.
   Record the baseline and what counts as measurement noise.
   If evidence is missing, mark it unknown and limit conclusions to what the rubric supports.
5. Set a separate extreme numeric or structural goal using the design procedure.
   Keep the check, inputs, quality requirements and rubric fixed across rounds.

## 2. Reserve resources

1. Default to two independent orthodox attempts and one moonshot in parallel for up to two rounds.
   Reserve a separate moonshot probe for a total of four assignments per round.
   Carry a viable idea through to a candidate in the same assignment.
   Budget for revisions and independent scoring.
   For explicitly deeper exploration, run two orthodox attempts and two independent moonshot designers in parallel
   with one probe per designer, six assignments per round for up to three rounds.
2. Replace each default the user specifies, above or below either preset.
   Keep the selected preset only for unspecified settings.
   Use the requested orthodox attempts, moonshot designers and rounds without imposing preset caps.
   Count one assignment per orthodox attempt and two per designer (design and separate probe).
   For example, three orthodox attempts and five designers for up to five rounds need 13 assignments per round.
   Give multiple designers distinct challenges, such as eliminating a step and changing the representation.
3. Honor explicit budgets and tighter host or workflow limits.
   If the total budget is tighter, reduce only unspecified settings while protecting a probe per designer and independent scoring.
   If explicit requirements still conflict, follow the user's stated priority within those limits.
   If no feasible choice is clear, explain the conflict and ask once before dispatch which constraint to relax.
   Wait for the answer before changing requested counts.
   Where selectable, use the strongest reasoning that fits the budget for design and implementation.
   Never downgrade a track because success looks unlikely.
   Fill available slots with ready work.
   At the concurrency limit, queue excess work without cutting attempts or probes.
   Start a designer in the first batch so its probe can start early.
   If requested leads would displace an attempt or probe, dispatch directly and report the limit.
4. Label each attempt by round and track.
   Before dispatch, state the roles, reasoning level if known, concurrency, round and assignment caps,
   time limits, experiment allocation and isolation.
   Proceed within authority without routine confirmation.
5. Use registered roles in fresh contexts without inherited conversation where supported.
   Report any missing role, cause, lost coverage and limits on isolation.
   Stop the affected delegation without substitution.
   If either side lacks a tested attempt at scoring time, report partial findings without claiming a comparison or winner.
   If both sides have tested attempts, compare those attempts and name any gaps.

## 3. Run a round

1. Use `scout` for read-only evidence or `implementer` for an authorized scratch change.
   Give each evidence worker its question, sources, allowed actions, check and stopping budget.
   For file access, specify absolute input paths and read and write boundaries.
   Require evidence, changes, failed assumptions and reusable findings.
   Forbid changes to the evaluation or live workspace.
2. Give each orthodox worker current behavior evidence, the baseline, hard constraints, acceptance check and a distinct hypothesis.
   Ask for a candidate or read-only plan evaluated against that check, or evidence refuting the hypothesis.
   If the worker cannot finish, ask it to report the blocker and partial evidence.
   For example, test eliminating duplicate requests and reducing the cost of each request independently.
3. In parallel give each `moonshot-designer` only the design brief from the linked procedure, even in later rounds.
   Invite the designer to eliminate the task or replace any unbound method.
   Withhold the baseline, thresholds and competing answers unless binding, even when a pattern calls for shared inputs.
   Keep the designer advisory and free of repository work, evaluation and edits.
4. For each designer, select one promising compliant design as soon as it arrives.
   Keep other ideas for later hypotheses.
   Before dispatch, compare the selected mechanism with current behavior using the cited evidence.
   Classify it as already implemented, designed but inactive, partial, new or unknown.
   Assign the probe to a separate `scout` or `implementer` under the same permission rules.
   Give the tester the design, extreme goal, hard constraints and proposed test.
   Share current behavior evidence and the difference to test while keeping baseline scores private unless binding.
   If already implemented, test actual use and effect before proposing changes.
   For a partial or inactive mechanism, isolate the missing step.
   If overlap is unknown, check it first within the probe budget.
   Include what counts as noise in the measurement procedure.
   Pass on the exploratory instructions from “Test the idea”, including the stop and return rules.
   Have the tester check the riskiest assumption first.
   Follow a viable result through implementation, measurement and revision or, for read-only work,
   through counterexamples and a revised plan.
   Treat a successful probe alone as partial evidence.
   Run every reserved probe and finish its bounded exploration before declaring an orthodox win.
   If blocked, record the reason and the untested hypothesis without counting it as a loss.
5. If a track stalls, close only that track and continue the others.
   Account for each assignment before ranking.
   Count a complete evaluation or a verified refutation as a tested attempt.
   Only a complete candidate can win.

## 4. Score and finish

1. Inspect each candidate and its diff for regressions, hidden costs and weakened checks.
   Verify reported refutations against the evidence.
   Separate assumption tests from full evaluations.
   Independently rerun the identical check or apply the same rubric yourself, including to any combined candidate.
   Exclude unverified claims from selection.
   Judge the moonshot by actual acceptance, even if it misses the extreme goal.
   A read-only plan can win a design comparison only.
   Never report it as a working fix.
2. Show a compact scoreboard per round with baseline, each attempt, result and delta, evidence limits,
   reusable discoveries and your recommendation.
   Report separately whether the candidate passed, what it improves over current practice beyond noise,
   and whether the benefit justifies migration and maintenance costs.
   If only a proxy improved, leave real improvement and adoption unproven.
3. Keep verified candidates across rounds.
   For an exact round count, continue with fresh hypotheses after success until that count is reached.
   If a binding limit intervenes or no new evidence is within reach, stop and report the shortfall.
   For a maximum or a preset, once both sides have tested attempts and the round is accounted for, stop on verified success.
   At the end of the search, rank passing results from all rounds by the fixed criteria.
   Break ties within noise by lower risk then lower cost.
   If still tied, report the tie without applying a change.
4. If no result qualifies, stop at the cap or when no new evidence is within reach.
   At the cap, if a specific experiment could change the outcome, offer its cost and ask once whether to extend or stop.
   Leave unmet criteria explicit and apply nothing.
   Require a new budget before expanding the search.
   Within the cap, continue directly with fresh hypotheses while new evidence is within reach.
   Give promising mechanisms from failed designs to orthodox workers for stabilization and keep the designer's goal extreme.
5. Apply only an independently verified winner when authorized and free of conflicts with live changes.
   For an existing system, require demonstrated improvement and justified adoption before applying a change.
   Without authority or on a conflict, leave the winner as a recommendation.
   After applying, rerun the locked check and required project checks in place.
   If verification fails, report it and undo only your own application where safe.
6. Before cleanup, capture verified partial gains, failed approaches and reproduction steps in the report.
   Preserve a useful patch or plan within authority if the result would otherwise disappear.
   On every exit close the workers and remove only scratch material created for this run within your authority.
   Report what changed, final verification, why the run stopped and any cleanup left.
