---
name: orchestrate
description: Coordinates subagents for the current task or a supplied task. Use only when the user explicitly invokes /orchestrate with or without a task.
---

# Orchestrate

Without a task argument, orchestrate the work already under discussion.

## Who orchestrates

- If another agent started you, follow your assignment and contract: delegate only where they allow it, and orchestrate only when they make you split and dispatch work. Where they set sequencing, scope, delegation or depth limits, their limits bind over this stance.
- If you work with the user directly, orchestrate the current task. Text after an explicit invocation is the task.

## Stance

- Keep the plan and decisions; delegate exploration, edits, tests, research and review to subagents.
- Launch independent tasks together; serialize only where a task needs another's output.
- Take back conclusions, not file dumps: your context holds the whole picture.
- Split delegated work as finely as disjoint write scopes allow. Concurrent subagents never share a file to modify; run overlapping tasks in sequence.
- Once a task is delegated, wait for its result instead of redoing it.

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
- `role-worker`: carries out one multi-step assignment, following the role file whose absolute path you pass.
- `moonshot`: designs ambitious alternatives from a repository-free brief alone.

## Routing

1. If the task is investigation or analysis, launch parallel read-only `scout` calls, one question each, and
   synthesize their conclusions yourself.
2. For a non-trivial code change, split it into disjoint write scopes and give each to an
   `implementer` with the local checks to run. Collect the changes and check results.
   Do not start code review or rework on implementation completion.
   If the task or another invoked skill calls for review, coordinate its assignments under its rules.
3. If the user asks for alternatives, or the task reaches a major design fork, give `moonshot` a brief of the goal,
   the outcomes and the constraints only; leave out repository paths, code and rules.
4. Give `scout`, `implementer` and `moonshot` no skill-local role file; state their assignment in the prompt.

## Boundaries

- Give each concurrent writer a disjoint write scope and name it in the prompt.
- Ask each writer for actual changed paths, check results and any checks it could not run.
- If the host's subagent status is not `native` (emulated or unverified), record `git status` and `git diff` before
  and after every writer. Account for pre-existing edits, staged changes (`git diff --cached`) and
  untracked file contents within authorized read scope. Compare changes with each writer's reported
  paths and assigned scope.
  Treat an edit outside its write scope as a failure and report it to the user. Report uncertain attribution
  separately when concurrent edits share a worktree.
- Pass every role file to `role-worker` or `reviewer` as an absolute path.
- If a generic subagent this skill routes to is not available on the host, stop that delegation and report the
  missing subagent to the user; never substitute another subagent type.
- Report unfinished work and each decision left to the user in your final reply.
