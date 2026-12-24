# Evidence and iteration

[Representative check](#representative-check-for-a-delegated-outcome) · [Pruning](#prune-investigations) ·
[Investigation](#investigate-an-uncertain-method) · [Selection](#compare-and-select) · [Repair](#failure-probes-and-repair)

1. State the concrete decision or intended flow and its current source/artifact identity.
2. For research, use evidence that addresses that decision.
   Verify time-sensitive facts against current primary sources and record links, limits and the recommendation.
3. For a clear change, implement and verify it directly without research or a trial.
   When the method is uncertain, use the investigation below at the point of choice, even during implementation.
4. Separate observed evidence from inference; an unavailable check or inconclusive experiment stays a gap.
5. Implement a representative flow end to end with commands to set up, run and verify it; add structure and tooling only as the implementation needs them.
6. Inside the agreed goal, replace features, technologies, data models, tests and documents when the retained result warrants it.
   Before keeping an experiment's result, compare its actual behavior with existing paths to the same outcome.
   If the experiment independently makes a decision that an existing path already makes,
   consolidate that decision under one owner and retire the redundant path within the agreed scope.
   If you keep separate paths, explain what each path controls and why the distinction matters
   (for example, different permissions, responsibilities or lifetimes).
7. Run applicable build, lint and tests, then exercise actual usage against the expected flow; a unit test alone does not establish usable interaction.
   If paths overlapped, verify who decides in the normal case and when inputs conflict, a default applies or no rule matches.
8. Record the exact command or interaction, relevant environment, source/artifact identity, observed outcome and coverage limitation.
9. When source or retained behavior changes, rerun the affected verification; keep unaffected evidence with its original identity and applicability.

Example evidence: `python app.py --add milk` then `python app.py --list`, with the actual output and tested revision. A mocked transcript is scenario input, not an observed product run.

## Representative check for a delegated outcome

1. Choose a task the intended user performs, its expected answers and failures that would invalidate the result.
   Use an existing check when it covers the request. Mark inferred criteria provisional.
   Only the user can change the goal or constraints.
2. Establish a baseline where possible. Preserve the best verified result, even if only the baseline qualifies.
3. Before claiming a gain, check required behavior under the same workload and conditions with the change disabled and enabled.
   Reject wrong answers and weaker checks. Repeat variable measurements and claim only gains distinguishable from noise.
   For example, showing only the first search hit loses the heading definition when a guide mentions it first.
   Check both that definition and a function outside its directory before crediting fewer hits.
4. If a measure misrepresents the task, explain the revision against the original target and what remains comparable.
   Without a comparable baseline, report observed behavior and what comparison needs, with no gain claim.
5. When an assumption fails, change strategy and recheck the choices it affected. Apply the repair rules below to repeated failures.
   Check actual usage against the allowance before spending more. An estimate alone sets no limit.
   For example, after five paid runs, try a useful sixth run if six are authorized. At a cap of five, pursue useful free steps only.
   If no useful authorized step remains, distinguish the observed blocker from proof of infeasibility.

## Prune investigations

Before starting or extending an investigation or trial, check the active mode.
During convergence follow `steering.md` instead of entering or repeating a trial.
In ordinary work, name the unmet outcome, the observation that would change the next action and when to stop.
If the goal is met, the benefit belongs to another goal or every plausible answer leads to the same action, skip the branch.
Continue other useful work toward unmet requirements.
Reopen a discarded approach only when changed inputs, constraints or evidence affect the decision.

Compare the best plausible contribution to the remaining gap with the cost of the next direct action.
Reserve effort for required verification. For example, with a 15-second gap, address a measured 20-second
bottleneck before exploring a cache that can save at most one second.

## Investigate an uncertain method

1. Name the assumption and the observation that would change the next action.
   If evidence contradicts it or a working result falls short, revisit the method immediately, even before any repair fails.
   Keep the goal and constraints fixed.
2. Within authority, seek relevant open-source code and its tests or issues using public search terms.
   Keep private inputs and project details local.
   From the source link and revision, identify the mechanism, a failure case and how local conditions differ.
   Turn that difference into a local prediction.
   If progress stalls with competing explanations, first try to reproduce a relevant upstream regression on safe local inputs.
   If access fails, identify the gap and continue with local evidence.
3. Keep a useful lesson in a local test or design choice.
   Before copying code or adding a dependency, check provenance, applicable licence obligations, compatibility, maintenance cost and authorization for that use.
   Exclude reuse if any check is unresolved or the verified benefit fails to justify the cost.
4. If observation settles the choice, act on it directly.
   Otherwise choose the cheapest authorized trial that could change the next action.

## Compare and select

Apply the checks below to every trial. Choose who compares the results before starting.

- For a single trial, the Host compares the candidate directly with the verified baseline under the same workload
  and conditions. No separate trial reviewer is needed.
- When approaches compete for the same decision, follow [competing trials](competing-trials.md).
  Defer selection in step 3 until independent reproduction of the baseline and each finalist,
  even if trials run serially or only one finalist remains.

Both paths require applicable task and project checks, representative usage and independent batch review.

1. Before each trial, set its question, absolute write boundary, execution method and stop condition.
   Fix the representative inputs, conditions and rejection criteria before measuring.
   Before risking the strongest verified result, preserve a recoverable revision or artifact of it without disturbing user edits.
   Before measuring a candidate, confirm that the measure separates a known-good case from a known-bad one.
   If no known-bad case exists, make one in a disposable copy inside the write boundary by degrading what the measure
   should detect, such as dropping a required result or adding a delay.
   Revise a measure that does not separate them, and report one you cannot test as unverified.
   Where feasible, reserve a separate representative case for confirmation.
2. Apply the representative check above to the candidate and the strongest verified result against the original target.
   Check complete outputs before timing.
   Count skipped required work as a failure and include displaced costs such as building an index.
   Alternate runs within the bound when order can bias the comparison.
3. End the trial at its stop condition.
   Keep the strongest verified candidate under the agreed criteria, retaining the eligible incumbent on a tie or inconclusive comparison.
   If none qualifies, report that gap.
4. While ordinary work remains authorized and the target remains unmet, return to investigation for a distinct affordable test that could change the choice.
   Continue other useful authorized work even after the trial ends.
5. When the target is met or no useful trial fits, run steps 7–9 of Evidence and iteration on the retained version if any, including the reserved case if available.
   Point the rerun instructions at that same version.
   If usage is blocked, identify the blocker, what remains unverified and what would enable verification.
6. At the next current-context checkpoint, tie the retained result and pending work to their respective sources.
   For a pending selection, record whether the candidates came from competing trials.
   Keep a counterexample and retry condition only while they affect the next choice.
   On resume, check source, environment, user edits and retry conditions before skipping or retrying a method.

For example, if profiling puts search time in traversal, test whether a child rule restores an ignored match.
Reject faster pruning that drops it. Reopen that approach when it accounts for child rules and replay the case.

## Failure probes and repair

1. Select normal-path, failure and integration probes from the changed behavior and the consequence of failure; for stateful work, assess malformed input, duplicate execution, cancellation/resume, stale state and partial failure where relevant.
2. Keep probes within existing authority, with no production writes. Record each expected signal with the step 8 evidence; mark unavailable probes unverified.
3. If a probe fails before valid product execution, call it a harness or environment failure only when evidence supports that, else keep the cause unknown. Product behavior stays unverified until a valid product probe passes, including after a harness fix.
4. Before another repair, compare the symptom, causal hypothesis, attempted change and new evidence.
   Keep a task brief's own repair bound.
   Without one, after two consecutive attempts show the same symptom without materially new diagnostic evidence, change strategy before another equivalent attempt:
   write down the premise the failed attempts share, then make an observation that would differ if it were false.
5. Evidence is material when it changes or tests a causal hypothesis, isolates a dependency or identifies a distinct failure; the same output repeated is not progress.
6. Continue safe, useful diagnosis within authority; when the necessary action is unavailable, report the blocker and next action. The strategy-change trigger neither caps authorized work nor marks completion. Rerun affected checks before claiming the original behavior passed.

Example: a fixture fails twice to start with the same import error; both runs assume it uses the project's environment, so print its interpreter and import path before another equivalent run, preserve the failure and keep the product probe unverified until it executes.
