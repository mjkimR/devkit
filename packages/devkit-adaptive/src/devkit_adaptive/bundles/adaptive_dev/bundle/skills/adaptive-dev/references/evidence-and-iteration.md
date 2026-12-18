# Evidence and iteration

1. State the concrete decision or intended flow and its current source/artifact identity.
2. For research, use evidence that addresses that decision; verify time-sensitive facts against current primary sources and record links, limits and the recommendation.
3. When documentation cannot settle feasibility, bound an experiment by question, absolute write boundary, execution method and stop condition.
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

## Failure probes and repair

1. Select normal-path, failure and integration probes from the changed behavior and the consequence of failure; for stateful work, assess malformed input, duplicate execution, cancellation/resume, stale state and partial failure where relevant.
2. Keep probes within existing authority, with no production writes. Record each expected signal with the step 8 evidence; mark unavailable probes unverified.
3. If a probe fails before valid product execution, call it a harness or environment failure only when evidence supports that, else keep the cause unknown. Product behavior stays unverified until a valid product probe passes, including after a harness fix.
4. Before another repair, compare the symptom, causal hypothesis, attempted change and new evidence. Keep a task brief's own repair bound; without one, after two consecutive attempts show the same symptom without materially new diagnostic evidence, change strategy before another equivalent attempt.
5. Evidence is material when it changes or tests a causal hypothesis, isolates a dependency or identifies a distinct failure; the same output repeated is not progress.
6. Continue safe, useful diagnosis within authority; when the necessary action is unavailable, report the blocker and next action. The strategy-change trigger neither caps authorized work nor marks completion. Rerun affected checks before claiming the original behavior passed.

Example: a fixture fails twice to start with the same import error; inspect its environment or import path before another equivalent run, preserve the failure and keep the product probe unverified until it executes.
