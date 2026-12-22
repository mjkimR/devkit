# Bounded discovery work

- If the collaboration method is undecided, read `.devkit/managed/essential/orchestration.md`.
- To compare independently developed premises, read only
  `.devkit/managed/essential/orchestration/council.md`.
- Keep this skill's roles, permissions and stop conditions in force.
- Give each worker only its assignment and role instructions. Keep pattern selection with the coordinator.

## Delegate a useful question

1. Select `idea-explorer` for one distinct premise, `evidence-researcher` for one decision-changing factual question,
   or `idea-challenger` for consequential assumptions and output usefulness after candidates exist.
2. Resolve the selected `roles/<role>.md` from the invoked `SKILL.md` directory, not the working directory or this
   reference; locate the skill first if its installed location is missing. Verify the file exists.
3. If `role-worker` is unavailable, stop that delegation and report its cause, such as a deselected `essential`
   bundle of devkit-essential, a selection without its `subagents` preset or a host without its projection; never
   spawn another subagent type in its place.
   Continue useful work inline without claiming independent execution, and disclose any shared-context limitation.
4. Give explorers common facts and owner constraints without peer conclusions or a preferred winner until first
   returns. Give researchers a question and decision informed rather than a conclusion to defend.
5. Before dispatch, even for read-only assignments, record the baseline within authorized scope. Include existing
   edits and untracked content, plus the index and HEAD in Git. Use one baseline per concurrent batch.
6. Pass the verified absolute role path and the assignment below to a `role-worker`, instructing it to read that
   file first. Leave unselected role bodies unread. Use a fresh context without parent inheritance where supported.
7. Wait for every started role or stop its unfinished assignment through the host. Report missing coverage.
8. Before accepting any return, compare changed paths, index and HEAD with the baseline and assigned boundaries.
   Reject out-of-bound writes as evidence and report them without resetting others' work.
   Disclose any verification or attribution gaps.
9. Compare actual returns with the assignment and inspected evidence; reopen sources for consequential gaps,
   contradictions or suspect support rather than repeating supported research. Preserve incompatible premises and
   supported objections instead of forcing agreement.
10. Stop at the main procedure's bound; further work needs a question whose answer changes the next decision.

## Assignment

Fill only the selected role's fields. Include the source and access rules in every assignment.

```text
Read <absolute installed role path> first.
Goal / decision informed / requested result / intended use:
Known facts, user decisions, constraints and open assumptions:
Explorer or researcher: candidate premise or factual question.
Challenger: <actual proposals, supporting evidence and comparison criteria inline or by absolute paths
within the read boundaries. Omit the preferred verdict.>
Sources / artifact identity / permitted search scope:
Absolute read boundaries (including the role file):
Absolute scratch directory and permitted note writes, or no writes:
Permitted tools/actions:
Expected return and source support:
Observable effort bound / stop condition:
Source and access rules: <copy the entire "Source and access rules" section of SKILL.md verbatim>
```

Role files provide behavioral instructions, not native sandbox, tool, model or permission settings.

## Scratch allocation

1. Allocate only when notes need files; choose a collision-free run under `.devkit/transient/deep-research/`
   and a separate task directory for each assignment that writes notes.
2. Before Git-backed writes, verify each exact directory is ignored and untracked with
   `git check-ignore --no-index <path>` and `git ls-files -- <path>`; stop allocation if not proven.
   Change no ignore rule. Outside Git, disclose missing verification and use only the authorized transient path.
3. Create the checked directories without overwriting; keep the run's question, intended use, constraints,
   assumptions and bound in its brief. Read an earlier run only when the owner names it as input.
4. Delete no scratch automatically.

Example: verify `.devkit/transient/deep-research/discovery-<unique>/` and its `explorer-a/` task path before creating
or writing either directory.
