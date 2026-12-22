# Current context, resume and voluntary adoption

Project-owned `.devkit/adaptive-dev.md` is the current context. Only the Host writes it; roles return evidence or drafts for it.

## When to write

Update it when a batch is complete (before it lands, as batch tier step 4 in `tiers.md`), before pausing or handing off, and at a failure checkpoint, even when checks fail.

Coordinate a single Host writer before updating shared context.
Reread the current version immediately before writing and preserve unrelated facts.
If ownership competes, contents changed or another task's facts would be overwritten, defer the write
until the owners agree on the current contents and intended update.

## Form

1. Create or update it from `.devkit/managed/adaptive-dev/templates/current-context.md` (read it, never execute it); never overwrite existing project content wholesale, and record references instead of secrets or PII.
2. Keep the H1 title, then a `Source: <commit>` line naming the last work commit the record describes by its hexadecimal commit ID of at least 7 digits, never `HEAD` or a branch name; commit the record after that commit.
3. Keep the kernel headings in this order: `Goal and intended usage`, `Retained decisions and current choices`, `Documents`, `Run and verify`, `In flight`, `Open questions and limitations`, `Next useful action`; then append the extension headings `uv run devkit adaptive extensions show` lists.
4. In `In flight`, keep the source identity, dirty or unmerged results, active ownership by assignment ID and the next recovery action of each; cross-check them with `uv run devkit adaptive boundary list`, which lists every recorded task with its scope, worktree, HEAD and dirty state.
   For each unfinished request, keep its unchanged `task` (including the original origin), goal, project,
   working source and matching assignment IDs here in prose. Keep it through final verification and repair,
   even when the sequence pointer drops. At the next update omit completed tasks.
   Keep binding constraints, pending requested comparisons and active convergence beside the matching task.
   Include the results in scope for finishing. Carry these facts in handoffs and omit them once the task ends.
5. While a batch sequence is in progress, keep its one sequence pointer entry in `In flight` and rewrite it in place by `batch-sequence.md`; it adds no heading.
6. Fill `Documents` as the template states; use `documents.md` for maintenance.
7. Remove superseded choices and experiments that no longer inform the product; keep an uncertainty, research-note link, surviving alternative or reopening condition while it informs the next decision. Link a retained research material by its `MAT-<slug>` ID, never a copy.
8. While a failed approach affects the next action, keep its reason, source identity, owner, surviving hypothesis, retry condition and next recovery action; recheck them on resume.
9. For an unfinished outcome, keep the request and constraints in `Goal and intended usage`.
   In `Run and verify`, identify the best verified result by recoverable revision or artifact and its checked inputs, or state that none qualifies. Keep unfinished work in `In flight`.
   In `Open questions and limitations`, give remaining allowances and which actions depend on unanswered decisions.
   In `Next useful action`, name the next authorized step or what would unblock it.
10. Run `uv run devkit adaptive context check` after writing; fix every `ADAPTIVE_CONTEXT_INVALID` finding until it passes.

## Resume

1. Read `.devkit/adaptive-dev.md` if it exists and run `uv run devkit adaptive context check`. Treat an `ADAPTIVE_CONTEXT_STALE` warning as a hint that the record trails the code: check its facts against the current files and source identity, never act on it as current state.
2. Run `uv run devkit adaptive boundary list`. Match each assignment to the live request and compare actual
   worktrees, HEADs, dirty paths and landing state in Git. Leave foreign or unattributed boundaries and worktrees untouched.
   Investigate missing or extra assignments. A request can be active without a boundary.
3. Before acting, complete the entry's continuation check and resolve extensions, governing documents and delegation rules.
   Restore the matched task's constraints and mode before redispatch or batch planning.
   Returning to a session preserves convergence. Follow `steering.md` until an explicit `/steer resume`.
   If the mode evidence conflicts, hold expansion while resolving it.
   Confirm the matched role stopped before treating its assignment as interrupted. Treat its result as unverified.
   For an interrupted trial, follow [Collect and redirect](competing-trials.md#collect-and-redirect)
   before dropping or reassigning it. Check and preserve every writing return before releasing ownership.
   For other assignments, run the task tier on a retained result, dispatch again or drop the assignment.
   Run `boundary clear` when the task joins the batch or is dropped.
4. If `In flight` holds a sequence pointer, confirm from Git whether the batch the record describes landed and continue by `batch-sequence.md`; a scratchpad is no resume source.
5. If the record is absent or stale, recover current facts from the implementation, run instructions and the user, not by reconstructing discarded experiments or the conversation.
6. Before relying on previous evidence, check actual limits and revalidate assumptions and results affected by changed source, inputs or constraints, even on a matching commit.
   When reviewing a challenged premise or asked about dependent choices, follow [choice impact](choice-impact.md) after these checks.
   For example, after two of five paid runs, confirm three remain and recheck a changed lookup locally while remote permission is pending.

## Recovery

Recover a lost contemporary task with its original ID and origin.
Only for live work predating task selection, resolve any conflicting attribution first and assign an ID once if absent.
Use `legacy-record` for the approach established by matching records.
If consistent records are insufficient, use `legacy-confirmed` only with user confirmation of the historical approach.
Missing evidence establishes neither approach. Recheck continuation before acting.

## Voluntary SDD adoption

1. On an explicit SDD adoption request from the user, explain to the user how to prepare the spec package and assets while the effective approach stays adaptive-dev. Once the `sdd-baseline` playbook in `spec:core` is available and the user invokes it or confirms that you run it, route the retained current facts to it; it owns readiness, exact activation effects and recovery.
2. Never activate SDD from this skill, infer graduation from size, time or experiment count, or reconstruct earlier delivery records; existing documents, context or the spec package are no activation decision.
