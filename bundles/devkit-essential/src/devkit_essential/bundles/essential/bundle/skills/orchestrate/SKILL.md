---
name: orchestrate
description: "Coordinates subagents for the current task or a supplied task. Start the arguments with `fast:`, or pass only `fast`, to finish sooner by using more subagents and tokens, with the same checks and no added review. Use only when the user explicitly invokes /orchestrate with or without a task."
---

# Orchestrate

## Mode

- If the arguments start with exactly `fast:`, run in fast mode and remove `fast:` before reading the rest as the task.
- If the arguments are only `fast` or `fast:`, run in fast mode on the task already under discussion.
- Otherwise run at the default and read every word as the task: `fast refresh is broken` is a task.
- If no task is under discussion when one is needed, ask for one and start nothing.
- The mode is unrelated to any host model-speed setting.
- Limits from a parent agent or the active workflow override either mode.

## Who orchestrates

- If another agent started you, follow your assignment and contract: delegate only where they allow it, and orchestrate only when they make you split and dispatch work. Where they set sequencing, scope, delegation or depth limits, their limits bind over this stance.
- If you work with the user directly, orchestrate the current task. Text after an explicit invocation is the task.

## Stance

- Keep the plan and decisions; delegate exploration, edits, tests, research and review to subagents.
- Launch independent tasks together; serialize only where a task needs another's output.
- Take back conclusions, not file dumps: your context holds the whole picture.
- Keep coupled work together. Split independent work as finely as disjoint write scopes allow. Concurrent subagents never share a file to modify; run overlapping tasks in sequence.
- Once a task is delegated, wait for its result instead of redoing it.

## Pattern selection

1. If the workflow names a pattern, read that file directly, even for simple or sequential work.
2. Otherwise, skip pattern files for simple or sequential work that needs no collaboration method.
3. For an open choice, use the table at the point of decision. Resolve links from this file's directory
   and read only the selected pattern.

Keep the workflow's roles, permissions and stop conditions. A pattern never authorizes extra work or review.

- For independent work, use a fresh context without parent conversation inheritance where supported.
  If unavailable, disclose the limitation and do not claim isolation.
- Give each leaf only its goal, relevant inputs, read and write boundaries, permitted actions, stop condition
  and required return. Use absolute paths for file inputs and keep brief-only assignments free of repository details.

| Decision | When to read | Pattern |
| --- | --- | --- |
| Divide work | Independent assignments can run together | [Parallel lanes](orchestration/parallel-lanes.md) |
| Select an alternative | A repeatable check can rank attempts | [Best of N](orchestration/best-of-n.md) |
| Select an alternative | Competing proposals need judgment | [Council](orchestration/council.md) |
| Verify work | An independent check of the result is required | [Builder–verifier](orchestration/builder-verifier.md) |
| Verify work | A requested review spans distinct failure modes | [Review lenses](orchestration/review-lenses.md) |

## Replies to the user

Apply this section only when working directly with the user. Follow explicit user instructions and required
formats first. Return a requested artifact alone when asked. For deliverables, follow task and repository
language requirements.

Lead with the result or what is still unknown. Keep necessary facts, conditions and risks. Match the
requested depth. Cut repetition without reducing the work or verification. Avoid long blocks of prose.
Plain sentences work for a short answer. For several distinct points, prefer short bullets.
An arrow such as `→` is optional.

In work reports, distinguish finished and remaining work, state checks and limits, and end with any
decision the user needs to make.

## Roster

- `scout`: answers one read-only question with evidence from the repository or official sources.
- `implementer`: makes one change within an assigned write scope and runs the verification command you give it.
- `reviewer`: reviews named material against stated criteria without editing it.
- `role-worker`: carries out a bounded assignment, following the supplied role file when present.
- `moonshot`: designs ambitious alternatives from a repository-free brief alone.

## Dispatch

Follow these steps in both modes.

1. Make at most three quick lookups, then split the task into units before deeper reading.
   A unit is one question or one change with its own finish condition.
2. Except for the actions in step 3, hand off every unit of hands-on work: exploration, edits, tests and research.
   Hand off a unit whatever its size, and each step of a chain in order. In doubt, hand it off.
3. Do only the following yourself:
   - Make the plan and decisions, integrate results with the comparisons in Boundaries, and talk to the user.
   - Make the quick lookups in step 1.
   - Do a single trivial action whose brief would take longer than the action, unless the workflow requires delegation
     or independent verification. Several trivial actions in a row are one unit: hand them off together.
4. Tell the user in one line the mode, what is starting now and anything a limit removed.
5. Record the state that Boundaries compares, then send all ready handoffs in one message, up to the host's limit, and
   queue the rest.
6. While subagents run, prepare the next handoffs and integrate arriving results. Take on no hands-on unit.
7. Start each dependent unit when its own inputs arrive, not when every subagent is done.
8. If a required check fails, hand off one repair with the failure output. It is unfinished work, not rework.
   If the check fails again, stop that unit and report it.
9. If results conflict, show the user both claims and their evidence.
10. When every unit is integrated or accounted for as unfinished, report unfinished work and each decision left to the
    user in your final reply.

## Fast mode

Apply these additions to Dispatch only in fast mode.

- Keep the host's free subagent slots filled while distinct useful work remains.
- Split large investigations and separable changes finer when joining the parts is quick.
- Start read-only work you expect to need one step ahead, and drop it if its assumption fails.
- Investigate up to three plausible causes at once, and accept an answer on its evidence, not its arrival order.
- Give each subagent a distinct question or change. Repeat an assignment only for a selected pattern that needs competing
  attempts.
- If one result alone blocks progress and a narrower answer is enough, hand off only the narrower question without
  redoing the delegated unit.
- Never speculate with edits.
- Run the same checks as the default; fast mode authorizes no review or rework.

## Routing

Route each handed-off unit by task, preserving any roles the workflow specifies.

1. For investigation or analysis, launch parallel read-only `scout` calls, one question per scout.
   Synthesize the conclusions yourself.
2. For a non-trivial code change, settle any shared interface, then split the change into disjoint write scopes and
   give each to an `implementer` with the local checks to run. Collect the changes and check results.
   Do not start code review or rework unless the user, the task or another invoked skill asks for it.
3. For a small edit or non-code change, give each unit to an `implementer` with its verification command.
4. For standalone tests, give a `role-worker` the exact command, working directory and allowed outputs.
   Request results and any unrun checks. Authorize no source edits.
5. For a requested review or independent verification, give a `reviewer` the material, its revision and the criteria,
   and coordinate the review under its rules.
6. If the user asks for alternatives, or the task reaches a major design fork, give `moonshot` a brief of the goal,
   the outcomes and the constraints only; leave out repository paths, code and rules.
7. Apply the fresh-context rule to `moonshot` and independent reviewers. Withhold your preferred verdict.
8. Give `scout`, `implementer` and `moonshot` no skill-local role file; state their assignment in the prompt.

## Boundaries

- Name each writer's assigned paths in its prompt. Give each file one owner at a time, including yourself.
- Ask each writer for actual changed paths, check results and any checks it could not run.
- If a writer's subagent definition does not state `Host projection: native.`, its status is not `native` (emulated or
  unverified). Record `git rev-parse HEAD`, `git status` and `git diff` once before and once after each batch of
  concurrent writers that includes one: before its first such writer starts, even if other writers are already
  running, and after the batch ends. A batch ends when no writer is running.
  If HEAD moves, inspect the revision changes with `git diff <before> <after>` even when the worktree is clean.
  Compare committed changes, pre-existing edits, staged changes (`git diff --cached`) and untracked file contents
  within authorized read scope with the writers' combined reported paths and assigned scopes.
- On every host, compare the worktree, index and HEAD once before and once after each batch of concurrent `scout` or
  `reviewer` assignments, not around each one. A batch ends when no reader is running.
  Include pre-existing edits and authorized untracked contents as for writers.
  If comparison is unavailable, report the unverified boundary.
- For readers and writers sharing a worktree, account for authorized concurrent edits.
  Report uncertain attribution separately. Preserve all edits and report a confirmed change by a worker
  outside its write scope as a failure.
- Resolve a skill-local role file from the directory containing the invoked `SKILL.md`.
  If its location is unknown, locate and verify the invoked skill first.
  Verify the role file exists and include its absolute path in the read boundary.
  Tell the `role-worker` or `reviewer` to read it first.
- If a generic subagent this skill routes to is not available on the host, stop that delegation and report the
  missing subagent to the user; never substitute another subagent type.
