# Steering an active task

Apply controls only after the entry's continuation check. Keep one mode per active task.
Start ordinary work without convergence. Never infer a mode switch from conversational phrasing.

## Apply the control

- `note`: keep the idea available in conversation. Leave the plan and writers alone.
- `consider`: assess the idea once at the next relevant choice using the investigation criteria.
  Explain the decision there or the deferral at wrap-up. The request alone starts no trial.
- `require`: keep the constraint until the user revises it or the task ends.
- `redirect`: revise the stated goal or priority and replan only affected work.
- `converge`: enter convergence now. Repeating it keeps the same finishing scope.
- `resume`: lift convergence on this task and reassess the next action under the remaining constraints.
  In ordinary mode leave the plan unchanged. Never restart deferred work automatically.
- `stop`: halt product work immediately. Follow Failure and interruption in `tiers.md` to stop or collect
  assigned roles, preserve dirty work and ownership, and checkpoint recovery. Skip integration and finishing.

For a correction, constraint or redirect, hold affected actions before they rely on invalid assumptions.
Notify affected writers and preserve their work before reassignment. Recheck dependent evidence.
Keep independent work moving within the mode. If requirements conflict, ask only about the conflict.
During convergence defer only the expansion needed to satisfy a binding constraint.
Block selection, integration and completion of incompatible results until the user resolves the conflict.
Continue independent finishing work. Only `/steer resume` permits expansion, and the constraint still applies.

## Convergence

Apply this limit before every next action, including delegation, recovery, trial follow-ups and batch planning.
Would omitting the action prevent safe retention, selection, integration, required checks, documentation or handoff
of a result already in hand? If not, defer it.

1. Freeze new investigations, candidates and unstarted batches. Identify existing results and outstanding checks.
   Stop or collect exploratory writers. Keep ownership until each return is secured and checked under
   `competing-trials.md` and `tiers.md`, including losing trials.
2. For a single trial, use the Host comparison in [Compare and select](evidence-and-iteration.md#compare-and-select).
   For competing trials, reproduce the baseline and existing finalists independently, even if only one remains.
   Keep the last verified result on a tie or when no challenger qualifies. If none is verified, report that gap.
3. Finish the retained scope under the usual authority and checks, including representative usage and batch review.
   Allow bounded repair of failures that prevent finishing. If repair would need a fresh experiment, preserve a
   verified fallback if available. Report the blocker and keep failed work recoverable under green landing.
4. Summarize deferred ideas as short follow-up notes in the closing report. Skip research, estimates, tickets
   and scheduling for these notes. At a checkpoint keep only resume-relevant ones in `Open questions and limitations`.
5. Compare the checked result with the original request. Separate achieved, unverified and unmet outcomes,
   including unattempted batches. Finish the narrowed request only when its required checks and handoff are
   complete. A partial result leaves the original shortfall visible.

Example: for a 50-second target and a verified 65-second run, report the 15-second gap.
Leave "Investigate caching" as a note without benchmarking it.
