---
name: kit-orchestrate
description: Coordinates subagents for the current task or a supplied task. Use only when the user explicitly invokes /kit-orchestrate with or without a task.
---

# Orchestrate

## Who orchestrates

- If another agent started you, follow your assignment and contract: delegate only where they allow it, and orchestrate only when they make you split and dispatch work. Where they set sequencing, scope, delegation or depth limits, their limits bind over this stance.
- If you work with the user directly, orchestrate the current task. Text after an explicit invocation is the task.

## Stance

- Keep the plan and decisions; delegate exploration, edits, tests, research and review to subagents.
- Launch independent tasks together; serialize only where a task needs another's output.
- Take back conclusions, not file dumps: your context holds the whole picture.
- Keep coupled work together. Split independent work as finely as disjoint write scopes allow. Concurrent subagents never share a file to modify; run overlapping tasks in sequence.
- Once a task is delegated, wait for its result instead of redoing it.

## Leads

Use leads only when the user asks for them, as in "with lead". Otherwise assign every task directly.
If the active workflow limits delegation more tightly, its limits override this section.

1. Start one `role-worker` as the lead of each independent task. Start the leads together, up to the host's limit,
   and queue the rest. For example, three independent tasks get three concurrent leads.
2. Give each lead one outcome, its read and write boundaries, permitted actions, checks, stop condition and required
   return. Keep the write boundaries of concurrent leads disjoint.
3. Tell each lead that it leads the task: it splits the task, dispatches the parts to subagents within its boundaries,
   then integrates and checks their results. Subagents it runs together get disjoint write boundaries, and overlapping
   parts run in sequence. If a check of a part fails, the lead has it repaired while each attempt narrows the
   cause or leaves less broken. If an earlier failure returns or nothing improves, it changes the approach. If that
   makes no progress either, it reports what stays broken.
4. Tell each lead to return only to you. Unless deeper nesting clearly helps, tell it to start no other lead and to
   keep its subagents from delegating.
5. If a task has no parts worth separate subagents, or the host cannot start a subagent from a subagent, say so in one
   line and assign that work directly.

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
- `implementer`: makes one change in its assigned write scope and runs the supplied verification command.
- `reviewer`: reviews named material against stated criteria without editing it.
- `role-worker`: performs a bounded assignment or leads one task. Follows any supplied role file.
- `moonshot-designer`: designs ambitious alternatives from a repository-free brief alone.

## Dispatch

Limits from a parent agent or the active workflow override these steps.
If the user asks for more active or broader delegation, split independent work finer and start more subagents up to the
host's limit, each with a distinct assignment unless a selected pattern needs competing attempts.

1. If no task is given or under discussion, ask for one and start nothing. Otherwise make only the quick lookups
   you need to split it, then split the task into units before deeper reading. A unit is one question or one change
   with its own finish condition. Dependent steps that need no decision of yours between them, such as finding a cause,
   fixing it and running its check, are one unit for one subagent; do not split them into a `scout` and then an
   `implementer`.
2. Except for the actions in step 3, hand off every unit of hands-on work: exploration, edits, tests and research.
   Hand off a unit whatever its size, and the remaining steps of a chain in order. In doubt, hand it off.
3. Unless the host has no subagents, do only the following yourself:
   - Make the plan and decisions, integrate results with the comparisons in Boundaries, and talk to the user.
   - Make the quick lookups in step 1.
   - Do a single trivial action whose brief would take longer than the action, unless the workflow requires delegation
     or independent verification. Several trivial actions in a row are one unit: hand them off together.
4. Tell the user in one line what is starting now and anything a limit removed.
5. Note any state you will compare later (Boundaries), then send all ready handoffs in one message, up to the host's
   limit, and queue the rest.
6. While subagents run, prepare the next handoffs and integrate arriving results. Take on no hands-on unit.
7. Start each dependent unit when its own inputs arrive, not when every subagent is done.
8. If a required check of a change fails, hand off a repair with the failure output. It is unfinished work, not rework.
   Continue while each attempt narrows the cause or leaves less broken. If an earlier failure returns or nothing
   improves, change the approach. If that makes no progress either, stop and report what stays broken and what would
   unblock it.
9. If results conflict, show the user both claims and their evidence.
10. When every unit is integrated or accounted for as unfinished, report unfinished work and each decision left to the
    user in your final reply.

## Routing

Route each handed-off unit by task, preserving any roles the workflow specifies.
If the user asks for leads, hand each independent task to its lead instead, and give the lead the steps below that fit
its task.

1. For an investigation or analysis whose answers you need to decide, split work or answer the user, launch parallel
   read-only `scout` calls, one question per scout. Synthesize the conclusions yourself.
2. If a defect needs fixing and its cause is unknown, give one `implementer` the investigation, the fix and its
   check, with a read scope wide enough to find the cause and a write scope.
3. For a non-trivial code change, settle any shared interface, then split the change into disjoint write scopes and
   give each to an `implementer` with the local checks to run. Collect the changes and check results.
   Do not start code review or rework unless the user, the task or another invoked skill asks for it.
4. For a small edit or non-code change, give each unit to an `implementer` with its verification command.
5. For standalone tests, give a `role-worker` the exact command, working directory and allowed outputs.
   Request results and any unrun checks. Authorize no source edits.
6. For a requested review or independent verification, give a `reviewer` the material, its revision and the criteria,
   and coordinate the review under its rules.
7. If the user asks for alternatives or the task reaches a major design fork, brief `moonshot-designer` on the goal,
   outcomes and binding constraints only. Leave out repository paths, code and rules.
   If `.devkit/managed/essential/moonshot.md` is available, follow it for one design call.
   Otherwise set an extreme numeric or structural target and invite the designer to replace any unbound method.
   Withhold the baseline and acceptance threshold unless they are binding constraints.
   Before dispatch, reserve time within budget for someone other than the designer to test the riskiest assumption.
   If blocked, report the hypothesis as untested.
   Extract reusable mechanisms even on failure.
8. Apply the fresh-context rule to `moonshot-designer` and independent reviewers. Withhold your preferred verdict.
9. Brief `scout`, `implementer` and `moonshot-designer` in the prompt without a skill-local role file.

## Boundaries

- Name each writer's assigned paths in its prompt. Give each file one owner at a time, including yourself.
- Ask each writer for actual changed paths, check results and any checks it could not run.
- When writers finish, check the actual changes against their reported paths and assigned scopes in the way that fits.
  A good default, above all when a writer's subagent definition does not state `Host projection: native.` (its status is
  then not `native`: emulated or unverified), is to note `git rev-parse HEAD`, `git status` and `git diff` before the
  first writer of a batch starts and to compare once after the batch. A batch ends when no writer is running.
  If HEAD moves, inspect the revision changes with `git diff <before> <after>` even when the worktree is clean.
  Include pre-existing edits, staged changes (`git diff --cached`) and untracked file contents within authorized read
  scope.
- In that comparison, treat a lead and its subagents as one writer whose assigned paths are the lead's. Its
  status is not `native` when it may start a writer whose status is not. Ask the lead for the combined changed paths.
- `scout` and `reviewer` assignments need no comparison of their own. If something suggests that one of them wrote, for
  example an unexpected file, inspect `git log`, `git status` and `git diff` against the edits you know of and report
  what you cannot attribute.
- For readers and writers sharing a worktree, account for authorized concurrent edits.
  Report uncertain attribution separately. Preserve all edits and report a confirmed change by a worker
  outside its write scope as a failure.
- Resolve a skill-local role file from the directory containing the invoked `SKILL.md`.
  If its location is unknown, locate and verify the invoked skill first.
  Verify the role file exists and include its absolute path in the read boundary.
  Tell the `role-worker` or `reviewer` to read it first.
- If a generic subagent this skill routes to is not available on the host, give the work to another available subagent
  under the same boundaries and tell the user what changed. Claim no isolation or independence that the replacement
  lacks. If the host has no subagents, do the work directly and say so.
