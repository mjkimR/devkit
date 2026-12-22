---
name: orchestrate
description: Coordinates subagents for the current task or a supplied task. Use only when the user explicitly invokes /orchestrate with or without a task.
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

## Routing

For a single local check or small edit fully specified in the current context, work inline if briefing
would duplicate the work and the workflow requires neither delegation nor independent verification.
Otherwise route by task, preserving any roles the workflow specifies.

1. For investigation or analysis, launch parallel read-only `scout` calls for independent questions.
   Sequence dependent questions and synthesize the conclusions yourself.
2. For a non-trivial code change, split it into disjoint write scopes and give each to an
   `implementer` with the local checks to run. Collect the changes and check results.
   Do not start code review or rework just because implementation finished.
   If the task or another invoked skill requests review, coordinate it under its rules.
3. For a small edit or non-code change, assign each independent change to an `implementer` with its verification command.
4. For standalone tests, give a `role-worker` the exact command, working directory and allowed outputs.
   Request results and any unrun checks. Authorize no source edits.
5. If the user asks for alternatives, or the task reaches a major design fork, give `moonshot` a brief of the goal,
   the outcomes and the constraints only; leave out repository paths, code and rules.
6. Apply the fresh-context rule to `moonshot` and independent reviewers. Withhold your preferred verdict.
7. Give `scout`, `implementer` and `moonshot` no skill-local role file; state their assignment in the prompt.

## Boundaries

- Name each writer's assigned paths in its prompt. Keep concurrent write scopes disjoint.
- Ask each writer for actual changed paths, check results and any checks it could not run.
- If the host's subagent status is not `native` (emulated or unverified), record `git rev-parse HEAD`,
  `git status` and `git diff` before and after every writer. If HEAD moves, inspect the revision changes
  with `git diff <before> <after>` even when the worktree is clean.
  Compare committed changes, pre-existing edits, staged changes (`git diff --cached`) and untracked file contents
  within authorized read scope with each writer's reported paths and assigned scope.
- On every host, compare the worktree, index and HEAD before and after a `reviewer` or `scout` assignment.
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
- Report unfinished work and each decision left to the user in your final reply.
