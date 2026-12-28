# Competing trials

While converging, follow `steering.md` and start no new trial.
Otherwise, complete the comparisons the user requested and all required checks even if the choice is settled.

For optional comparisons, use applicable references and previous results to rule out candidates before starting trials.
If one observation can settle the choice, replace the optional comparison with the ordinary path in [evidence and iteration](evidence-and-iteration.md).
Run an optional comparison only when distinct hypotheses still compete and the answer is worth the effort.

1. Compare like with like: give every trial the same starting source, workload, environment and required checks, and
   decide beforehand how you will rank them.
2. For optional trials, start with the smallest probe that could rule an approach out and stop a ruled-out trial early.
3. If one result could eliminate other optional trials, get it first. Run independent trials in parallel when useful.
   Attempts that edit the same files need separate worktrees, or one after another.
4. Before you drop or replace a trial, keep what you may need again: its base, contents and check results.
   Redirect the freed effort where it can still change the choice. For example, when a scheduling race corrupts a clean
   build, use it for a cold-cache challenge of the caching trial.
5. Before you choose, make sure each finalist passes the required checks on its exact contents. A faster result that
   skipped required work does not count. When the choice matters or is close, have an agent other than the author
   reproduce it.
6. Keep the last verified result on a tie or when no trial qualifies, and report the gap.
7. If you combine trials or reapply a dropped one, check the exact result again before you use it.
