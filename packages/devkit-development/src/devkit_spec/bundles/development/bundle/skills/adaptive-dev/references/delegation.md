# Delegation

## Choose and partition

1. Work directly when a separate context adds no useful evidence; no action requires every role or a fixed team sequence.
2. Pick a role from `uv run devkit adaptive extensions show`: `planner` for read-only partitioning, `clarifier` for product questions, `implementer` for a bounded change, `reviewer` for an independent review and `documenter` for the batch document step, or a domain role the extensions add. Pick `lead` only under [Leads](#leads).
3. Partition by independently checkable deliverables and dependency edges, not file count or activity labels; give tasks that run together disjoint write scopes, or sequence them.
4. For a task that depends on a shared interface, name the interface owner, agreed version and source or artifact identity; if the task worktree lacks that version, pass the contract as explicit input or defer the task. If the interface changes, reassess dependents before accepting their results.

For competing trials, follow [competing trials](competing-trials.md) before dispatch and through selection.

## Choose the context

- If a lookup takes less effort than briefing a role, do it directly.
- If a search would fill the Host's context with irrelevant output, delegate a bounded question and request the finding and its source location.
- If several tasks need the same fact, verify it once per source version and include the evidence in each dependent brief.
- For a follow-up on the same question or a repair within the same scope, resume the original agent if its evidence is current and the host supports resumption.
- If resumption is unavailable, give a fresh agent the relevant source locations, prior attempts and open question.
- For independent review, unrelated work or stale context, start fresh and verify against the current source.

## Assignment brief

Before each dispatch or retry, run the entry's continuation check in the assignment checkout.
Include the unchanged `task` (`task_id`, `approach`, `origin`), goal, project and working source in either brief.
Tell the role to return missing or inconsistent evidence to the Host before acting.
Use a separate assignment ID for `boundary snapshot --task` and keep its link to the request.

In both briefs, pass the applicable user constraints and active mode.
During convergence, identify the results in scope for finishing and limit the assignment to that work.

Include these constraints in both briefs:
- Run `uv run devkit get-context development` and read `.devkit/managed/development/context/adaptive-dev.md` once per context and after context loss.
- Follow governing documents and report conflicts to the Host.
- Roles never delegate and never address one another. Each returns only to the Host. For a `lead`, replace this line with the limits in [Leads](#leads).
- If another task's required output is missing from the brief, return `needs_input`.

Give every writing task one brief with:

- one owner role and its role file (below);
- the literal write scope, as repository-relative path prefixes, and the worktree; when a `boundary.hub_only` path that `uv run devkit adaptive extensions show` prints falls under the scope, name it as Host-only;
- commit authority, granted or not, and not granted while writers share a [worktree](#worktrees);
- the dependency or `none`;
- the task-tier checks from `uv run devkit adaptive plan --tier task --paths <path>...` for the planned paths;
- the governing documents by ID, by absolute path where a document has no ID, or `none`;
- the source/base identity, permitted actions, stop condition, completion evidence and expected return fields;
- the expected integration: how and when the result joins the batch;
- an optional repair bound for equivalent repair attempts; without one, the Host applies the no-progress guidance of `references/evidence-and-iteration.md` (Failure probes and repair).

Give a read-only task (`planner`, `clarifier`, `reviewer` or a `lead` whose task writes nothing) one brief with the goal or question, the material to read, the source/base identity, the governing documents or `none`, read-only permitted actions with no write scope or commit authority, the stop condition and the expected return fields; it needs no `boundary snapshot`.

Before dispatch of a writing task, record the brief with `uv run devkit adaptive boundary snapshot --task <id> --scope <prefix>... [--commit] [--worktree <path>]`.
Run `uv run devkit adaptive boundary check` before dispatch.
On `ADAPTIVE_SCOPE_OVERLAP`, narrow a scope with `snapshot --replace` or sequence the tasks, then repeat the check until it passes.
Run `uv run devkit adaptive boundary clear --task <id>` when the task joins the batch or is dropped.
Before you merge the base into a task worktree, run `uv run devkit adaptive boundary audit --task <id>`; merge only when it passes, then record the merged HEAD with `uv run devkit adaptive boundary snapshot --task <id> --replace`, which keeps the recorded scope, worktree and commit authority unless you restate them.

Example brief for an `implementer`:
- Read `<project>/.devkit/managed/development/adaptive/roles/implementer.md`. Extension overlays: `none`.
- Project `<project>`, goal: preserve quoted fields in CSV imports. Assignment `parser-fix` for `{"task_id":"build-7","approach":"adaptive-dev","origin":"/adaptive-dev"}`.
- Return missing or inconsistent evidence to the Host before acting.
- Follow the governing document and report conflicts. Return only to the Host, without delegating or contacting peers.
  If another task's required output is missing from the brief, return `needs_input`.
- Fix the parser in `<project>` at `<base-commit>`. Edit only `src/parser/` and `tests/parser/`. Another writer edits `src/export/` there, so stage and commit nothing, run no command that writes outside your paths and report a failure outside them.
- Converging. Finish only the quoted-field fix in the existing parser. Preserve the CSV format.
- Dependency `none`. Governing document `CAP-<AREA>-<slug>`. Run `parser-lint`.
- Stop after the fix and check, or report a blocker. Return status, base commit, actual changed paths, check outcomes and unverified areas.
- The Host commits the change after the task tier passes for both writers.

## Kernel roles

1. Invoke a kernel role as the essential bundle's generic subagent its role file names in `subagent:` (`role-worker`, `implementer` or `reviewer`), through the host's registered-role mechanism, so its execution settings apply.
2. Name the kernel role file as that subagent's role file: the absolute form of the `file` path `extensions show` prints, which is `.devkit/managed/development/adaptive/roles/<role>.md` or its project override.
3. List in the brief, in the printed order, every extension overlay whose `extends` names that kernel role; the child reads them after the kernel role file.
4. Invoke a domain role on the subagent `extensions show` prints for it as `base`; if it prints a `file` for that role, name the absolute form of that path in the brief as the subagent's role file.
5. If the generic subagent is unavailable, stop that delegation and report the missing subagent; never fall back to another subagent type.

## Leads

Use leads only when the user asks for them, as in `with lead`. The request holds until the task ends or the user withdraws it.

1. Dispatch one `lead` for each independent task and start the leads together, up to the host's limit. Sequence tasks whose write scopes overlap.
2. If the task writes, give its lead a writing-task brief and one `boundary snapshot` whose scope covers every write of the task. Its subagents get no record of their own. Choose its worktree under [Worktrees](#worktrees); if it shares one, name the other tasks' scopes in the brief.
   If the task writes nothing, such as comparing three libraries, give its lead a read-only brief without a worktree or snapshot and allow only read-only subagents.
3. State in the brief that the lead splits its task and dispatches the parts, that it starts no other lead, that its subagents never delegate or commit, and that parts with disjoint write paths run together in its worktree while parts that share a file run in sequence.
4. If a task has no parts worth separate subagents, or the host cannot start a subagent from a subagent, say so in one line and dispatch a direct role.
5. When a writing lead returns, run the task tier on its whole result. A review inside the lead's task never replaces the batch `reviewer` pass.
6. If you stop a lead, confirm that its subagents stopped too before you release its scope.

Example: for "with lead: try a cache, try batching the writes and fix the login bug", dispatch three concurrent leads when their scopes are disjoint. If both trials edit `src/store/`, run those two in sequence and the login fix beside them.

## Hub-only collaboration

- On `needs_input` for another task's output, dispatch the producing task first.
  Then dispatch the waiting task again with that output in its brief.
- No role, a lead included, writes `.devkit/adaptive-dev.md` or integrates into the final target.

## Worktrees

1. Run writers with disjoint write scopes together, up to the host's limit, by default in the one checkout you work in. Run tasks that share a file in sequence. For example, run one `implementer` on `src/parser/` beside another on `src/export/`.
2. Arrange separate worktrees when you judge that sharing would disturb the work, for example when a `lead` should commit its own steps or one trial's edits would change another trial's result.
   Create one with `uv run devkit worktree start|status|finish` on a `dev-<slug>` branch where the harness is installed, else by the project's documented Git procedure.
3. While writers share a worktree:
   - Tell each to stage and commit nothing, to run no command that writes outside its scope, such as a repository-wide formatter, and to report a failure outside its scope instead of fixing it.
   - Start another writer with a disjoint scope whenever it is ready, after its own `boundary snapshot`. To edit there yourself, record a boundary for your paths too.
   - Commit nothing until all of them have stopped, and then run the task tier for each. `boundary audit` leaves out a path that another recorded task of the worktree changed inside its own scope, so keep every record until all audits pass.
     It cannot tell which writer edited a path, so also compare the paths each writer reports with its scope.
   - After that, run shared formatters, generators and builds yourself, commit the combined result when you have commit authority and clear the records.
4. Write shared glue only after the tasks it touches return.

## Returns

1. On an emulated host, compare actual source, index and HEAD before and after, report the substitute boundaries and claim no native isolation.
2. Wait for each dispatched role and check its evidence against the brief. For writing tasks, verify actual changes and evidence with the task tier.
   Reject out-of-scope writes or invented authority without resetting another actor's work.

Pass no model or effort override when you dispatch a role; the project's subagent model policy applies. The caller's lifecycle decides required records: adaptive iteration requires no SDD envelope or per-change record, and role selection grants no product decision, commit authority or current-context write.
