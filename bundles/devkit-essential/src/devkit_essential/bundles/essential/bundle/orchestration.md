# Orchestration stance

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
