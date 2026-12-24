# Current context, resume and voluntary adoption

Project-owned `.devkit/adaptive-dev.md` is the current context. Only the Host writes it; roles return evidence or drafts for it.

## When to write

Update it when a batch is complete (before it lands, as batch tier step 4 in `tiers.md`), before pausing or handing off, and at a failure checkpoint, even when checks fail.

Coordinate a single Host writer before updating shared context.
Reread the current version immediately before writing and preserve unrelated facts.
If ownership competes, contents changed or another task's facts would be overwritten, defer the write
until the owners agree on the current contents and intended update.

## Form

1. Run `uv run devkit status --bundles`. In `synchronized_assets`, read the path for `development:current-context-template`.
   Use `.devkit/overrides/development/adaptive/templates/current-context.md` when selected, otherwise `.devkit/managed/development/adaptive/templates/current-context.md`.
   If the asset is missing, stop and report the missing selection or sync.
   Read the template without executing it. Preserve existing project content and record references instead of secrets or PII.
2. Keep the H1 title, then a `Source: <commit>` line naming the last work commit the record describes by its hexadecimal commit ID of at least 7 digits, never `HEAD` or a branch name; commit the record after that commit.
3. Keep the kernel headings in this order: `Goal and intended usage`, `Retained decisions and current choices`, `Documents`, `Run and verify`, `In flight`, `Open questions and limitations`, `Next useful action`; then append the extension headings `uv run devkit adaptive extensions show` lists.
4. In `In flight`, keep the source identity, dirty or unmerged results, active ownership by assignment ID and the next recovery action of each; cross-check them with `uv run devkit adaptive boundary list`, which lists every recorded task with its scope, worktree, HEAD and dirty state.
   For each unfinished request, keep its unchanged `task` (including the original origin), goal, project,
   working source and matching assignment IDs here in prose. Keep it through final verification and repair,
   even when the sequence pointer drops. At the next update omit completed tasks.
   Keep binding constraints, a request for leads, pending requested comparisons and active convergence beside the matching task.
   Include the results in scope for finishing. Carry these facts in handoffs and omit them once the task ends.
5. While a batch sequence is in progress, keep its one sequence pointer entry in `In flight` and rewrite it in place by `batch-sequence.md`; it adds no heading.
6. Fill `Documents` as the template states; use `documents.md` for maintenance.
7. Before trimming superseded detail, [retain choices](#retain-choices) and [verify recovery](#verify-recovery).
   Keep uncertainties, research-note links, surviving alternatives and reopening conditions that inform the next decision.
   Link a retained research material by its `MAT-<slug>` ID, never a copy.
8. While a failed approach affects the next action, keep its reason, source identity, owner, surviving hypothesis, retry condition and next recovery action; recheck them on resume.
9. For an unfinished outcome, keep the request and constraints in `Goal and intended usage`.
   In `Run and verify`, identify the best verified result by recoverable revision or artifact and its checked inputs, or state that none qualifies. Keep unfinished work in `In flight`.
   In `Open questions and limitations`, give remaining allowances and which actions depend on unanswered decisions.
   In `Next useful action`, name the next authorized step or what would unblock it.
10. Run `uv run devkit adaptive context check` after writing the candidate.
    Fix every `ADAPTIVE_CONTEXT_INVALID` finding until it passes and verify recovery before replacement.

## Retain choices

1. For each consequential question, record the chosen option, who decided (user or Host), rationale,
   evidence, viable alternatives and when to reopen it. Distinguish working assumptions from user decisions.
2. Use `spec.md` or optional `decisions.md` in a workspace. For immediate work use existing product notes
   or keep the facts inline. Link experiments and promote durable project decisions to the project's decision documents.
   Link back to their full IDs. When a choice changes, link its replacement and explain why.
3. Give a shared assumption or earlier decision one stable reference and link each dependent choice to it.
   For example, link both deferring cancellation and omitting progress to `decisions.md#import-duration`
   and its measured input. Follow `choice-impact.md` for identifying an exact premise.

## Verify recovery

1. Before rotating or upgrading the checkpoint, preserve the previous usable version in Git.
   Preserve newer uncommitted facts separately and coordinate the single writer before proceeding.
   Compare each active and paused task separately, including extension content, prior source, verification gaps and assignments.
   Keep all required facts inline, including immediate work without a directory. Add workspace links beside them.
2. In a fresh checkout of the candidate recover each task from the checkpoint and retained files alone.
   Match the original task, goal, project, source, ownership, next action and remaining limits to the previous facts
   and verified changes. Follow links through the workspace, pickup evidence, shared premises and supporting files.
   Check the exact destination, section and evidence for every choice before replacing supplemental detail with links.
3. On a broken link, failed check or missing fact, report the gap and keep the previous usable facts.
   If already replaced, restore those facts from the saved version without overwriting concurrent changes.
   Repair the destination or retain the detail inline, then repeat both checks.
   After verified completion or published return remove only the ended task's in-flight entry.

## Resume

1. Read `.devkit/adaptive-dev.md` if it exists and run `uv run devkit adaptive context check`. Treat an `ADAPTIVE_CONTEXT_STALE` warning as a hint that the record trails the code: check its facts against the current files and source identity, never act on it as current state.
   For a recorded workspace, follow `shared-backlog` to check the published owner, attempt status and original evidence.
   Verify recovery even on a matching commit. Never reopen a returned or completed task from an old checkpoint.
   For a paused task, retain its original task object and verify continuation before publishing the resume.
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

1. On an explicit SDD adoption request from the user, explain to the user how to prepare the devkit-development package and assets while the effective approach stays adaptive-dev. Once the `development/sdd-baseline` playbook is available and the user invokes it or confirms that you run it, route the retained current facts to it; it owns readiness, exact activation effects and recovery.
2. Never activate SDD from this skill, infer graduation from size, time or experiment count, or reconstruct earlier delivery records; existing documents, context or the devkit-development package are no activation decision.
