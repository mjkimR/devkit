# Delegation

Reach the goal with whatever orchestration you judge best. You decide the pattern, the number and kind of subagents,
how deep they nest, what they may do, where they work and how their results are checked. Outside the reading order below, no role, sequence, team
size, record or worktree is required.

## Limits

The first four limits prevent certain loss. Project Steering timing alone is an exception to that test.

1. Let only one agent at a time edit a given file in a worktree. Run tasks that share a file in sequence, or give each
   its own worktree. For example, run one `implementer` on `src/parser/` beside another on `src/export/`.
2. While several agents write in one worktree, let only one commit there, once the others have stopped.
3. Keep other agents' and the user's unfinished work. Never reset or overwrite it to clear the way.
4. Pass on no authority you lack: the user's goal, constraints and permissions bind every subagent.
5. If you set direction, read project Steering in full at the outset of a delegated outcome before defining success,
   framing options or choosing the first experiment. For any task, apply the read before framing a new or reopened
   design. Follow the scope and reuse rules in “Read project Steering” in `.devkit/managed/development/context/project-steering.md`.

## Choose a pattern

Work directly when a separate context adds nothing. Otherwise combine these freely and change them as you learn:

- **Parallel implementers**: split independent edits by path and run them together in one worktree.
- **Leads**: give a task to a `lead` that splits it and runs its own subagents.
- **Scouts**: ask distinct, bounded questions in parallel and share each answer and its sources with the tasks that need it.
- **Competing attempts**: if applicable evidence leaves a choice open, compare the remaining alternatives using [competing trials](competing-trials.md).
- **Builder and verifier**, **review lenses** or **council**: use independent eyes where a mistake would be costly.

When the user names a pattern, use it. For `with lead`, start one lead for each independent task and run the leads
together. Keep that request until the task ends or the user withdraws it.

## Brief

Give each agent what it needs to finish without asking back:

- the goal, the material to read and what to return;
- the evidence behind settled choices and where it applies;
- for open choices, relevant observations, what they rule out, their limits and what remains unresolved;
- for a writer, the paths it may edit, any Host-only path among them and whether it may commit;
- whether it may start subagents or talk to other agents, when it should. Nesting needs a `lead` or another agent that
  can start subagents; `implementer` and `reviewer` cannot;
- the checks to run, the governing documents and user constraints that apply, and any agreed interface it depends on;
- the unchanged `task` (`task_id`, `approach`, `origin`).

Recommended when a decision could change the assignment: give the purpose and the settled decisions as
`.devkit/managed/development/context/settled-decisions.md` shows. This is no further limit.

When instructions change or before using a result, follow “Recheck affected work” in
`.devkit/managed/development/context/working-context.md` even without notes.
Keep brief-only roles within their limits. Send any authorized change in the brief itself.

At first delegation, optionally bind a distinct thread after sending the brief.
If the read scope allows optional notes, follow `.devkit/managed/development/context/working-context.md`
and include this reminder in the brief.
“After loss reload development guidance. Even without a hook or remembered assignment,
on a distinct thread within your read scope, run `uv run devkit context refresh` without input in the bound checkout.
Use `request` to find the original task in the handoff or `.devkit/adaptive-dev.md` under `In flight`.
Have the Host confirm or reissue the brief and reload approach and role guidance before acting.
Use `uv run devkit context refresh --confirm` for an independently verified assignment.”
Keep the brief alone for a reader without access or a brief-only designer.

In a shared worktree, also tell each writer to avoid commands that write outside its paths, such as a repository-wide
formatter, and to report a failure outside them instead of fixing it.

Settle an interface before the tasks that depend on it write in parallel, or run them in order.

Example: "Fix quoted fields in the CSV parser in `<project>`. Edit only `src/parser/` and `tests/parser/`, commit
nothing and run no repository-wide formatter: another writer edits `src/export/`. Run `parser-lint`. Return the changed
paths, the check results and anything unverified."

Before splitting work, follow [Governing documents](documents.md#governing-documents).
Name each governing ID-free topic by absolute path to each affected agent. Have them return conflicts.
Give a fresh designer access to the whole project collection within authority, even after a first experiment.
For a settled implementation, pass the applicable constraints. An unrelated aspiration adds no obligation.

## Roles

1. Use a kernel role, a domain role that `uv run devkit adaptive extensions show` prints, a generic subagent or a plain prompt.
2. For a kernel role, start the generic subagent its role file names in `subagent:` and name the absolute form of the `file` path that `extensions show` prints.
   List the extension overlays whose `extends` names that role; the child reads them after the role file.
3. For a domain role, start the subagent printed as `base` and name its printed `file`, if any.
4. If a subagent type is unavailable, use another way to do the work and say what changed.

## Aids

- **Worktrees**: the checkout you work in is the default. Arrange separate ones when that helps, for example when two
  attempts edit the same files or an agent should commit its own steps. Create one with
  `uv run devkit worktree start|status|finish` on a `dev-<slug>` branch, else by the project's Git procedure.
- **Boundary records**: when several writers run, `uv run devkit adaptive boundary snapshot --task <id> --scope <prefix>... [--commit] [--worktree <path>]`
  records a scope, `boundary check` finds overlaps within a worktree, `boundary audit --task <id>` finds edits outside the scope and `boundary clear --task <id>` removes the record.
  An audit leaves out what another recorded task of the worktree changed inside its own scope, so audit all of them before you commit or clear any. Before a new round of writers, clear the records left from the last one.
  Let a follow-up on the same paths continue under the returned task's record. An audit cannot tell which writer edited a path, and it also reports your own edits.
- Check what an agent returns against the actual change before you rely on it.

Adaptive iteration requires no SDD envelope or per-change record.
