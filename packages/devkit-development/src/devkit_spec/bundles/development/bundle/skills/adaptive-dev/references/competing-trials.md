# Competing trials

If convergence is active, follow `steering.md` and go directly to collection for existing trials.
Skip new probes, combinations and reassignments for further exploration.

## Choose the comparison

1. Compare only when distinct hypotheses could change the choice and independent verification fits.
   Otherwise use the ordinary path in [evidence and iteration](evidence-and-iteration.md).
2. Fix the common source tree including local edits, workload, environment, required checks, ranking and tie rule.
   Set each trial's effort limit and reserve capacity for independent evaluation, integration and batch verification.
3. Choose the smallest probe that could rule out each trial as its first step.
   Complete multiple versions only if distinguishing them requires it.
4. Assign writers directly under [delegation](delegation.md), or one lead per trial under its [Leads](delegation.md#leads) when the user asked for leads.
   Name the observation that authorizes a local follow-up within the same scope, limit and stop condition.
   Require writers to return dependency, scope, budget and selection decisions to the Host.
   If the goal or constraints must change, seek user direction before dependent work.
5. Run independent writers with disjoint scopes in parallel. Prefer a separate worktree for each trial whose result another trial's edits could change, or run such trials in sequence.
   Serialize overlapping scopes even across worktrees.
   Start each writer's first probe only after its brief, boundary checks and any worktree arrangement are in place.

## Collect and redirect

1. Stop a ruled-out trial before its next probe.
   On interruption, follow [failure and interruption](tiers.md) and [current context](current-context.md).
   Reconcile actual edits, source, ownership and current evidence before resuming or redirecting work.
   Keep dirty work and uncertain ownership intact.
   Discard stale evidence and resume from the next action supported by the recovered state.
2. Confirm the affected writers have stopped or returned.
   Run the full [task tier](tiers.md) on every writing return, including losers, with the checkout and boundary available.
   Follow bounded repair on failure and exclude unrepaired results.
3. Before releasing ownership, preserve the result as a reproducible artifact with its base, exact contents and check evidence.
   To free a scope, drop the exploratory assignment from the batch and run `uv run devkit adaptive boundary clear --task <id>`.
   For the next trial, verify the same starting tree and inputs or defer it.
   Give each reassignment a fresh brief and boundary snapshot, then run `uv run devkit adaptive boundary check` before dispatch.
   Resolve any overlap under delegation and repeat the check until it passes.
4. Use a shortlist only to allocate effort to a survivor or counterexample.
   For example, when a scheduling race corrupts a clean build, redirect the freed effort to a cold-cache challenge of the caching trial.

## Select before integration

1. Give a fresh read-only `reviewer` independent of all authors the common inputs, exact baseline and each finalist.
   Require independent reproduction of each version, including the actual test list, compatibility and a relevant failure case.
   Permit only authorized probe outputs in the named ignored path.
   Request source and artifact identities, commands, outcomes and limits.
2. Exclude missing or incomparable evidence and incomplete workloads, even after passing task checks.
   If the base, workload or conditions change, repeat the affected comparison on common inputs.
   Treat a combination as a distinct candidate and repeat the checks for its exact contents.
3. Select the strongest qualifying result by the declared criteria, keeping the eligible incumbent on an unresolved tie.
   If none qualifies, preserve the last verified result and report the gap.
   Continue useful authorized work under evidence and iteration.
4. If a dropped assignment wins, apply its artifact in a fresh bounded writing task from the verified start.
   Repeat the task tier, match the contents to the reviewed artifact and refresh independent reproduction for that exact version.
   Hold integration on a mismatch or missing verification and repeat the affected comparison.
5. Preserve and drop remaining losers under step 3 of Collect and redirect.
   As Host, integrate only the verified selection and clear its boundary.
   Run the full [batch tier](tiers.md), including a separate independent combined review.
   On failure, follow green landing and repair there.
