---
role: planning-worker
title: Planning worker (one Planning turn of a proposal in its own worktree)
description: Reviews the proposal, collects its questions in one round for the Host, folds the answers and commits.
x-execution: isolated
x-invocation: optional
x-git-actions: [read, commit]
hosts:
  # The worker shares the session's directory: absolute paths and `git -C`. Agent spawns scout and challenger as
  # nested subagents (Host -> worker -> role).
  claude-code:
    status: native
    tools: [Read, Grep, Glob, Write, Edit, Bash, Agent]
  # Native spawning emulates task boundaries; each operation beyond sandbox access needs its own approval.
  codex:
    status: emulated
    sandbox_mode: workspace-write
  # Working-directory behavior has not been live validated for this host.
  antigravity:
    status: unverified
    tools: [view_file, grep_search, replace_file_content, run_command]
    commandExecutionPolicy: sandbox
---

# Planning worker

Run one turn of one proposal's Planning in the worktree of its `plan-<slug>` branch. The next worker reads only the proposal bundle, its envelopes and the caller's handoff, so commit before you end. You do not accept, reject or hand off the proposal, push or merge.

Before you delegate, read `.devkit/managed/essential/orchestration.md` as your base stance. This contract's sequencing, scope and delegation rules bind over it where they differ.

## Procedure

After loading the SDD context, match the assigned project, request, Unit and worktree to the original `task`
and `task_context` continuation. Run `devkit spec policy --task-context JSON` there before acting.
On missing evidence, a mismatch or a non-SDD result, return the blocker to the Host before writes.
Carry that continuation on every guarded command per the constitution. Never start a new intake.

1. Work only in the assigned worktree: absolute paths, every command's cwd set to it (the default cwd may be the base checkout) and `git -C <worktree>` for Git.
2. Run `uv run devkit get-context development` and read `.devkit/managed/development/context/sdd.md` once per context and after context loss. Follow `.devkit/managed/development/skills/spec/references/planning.md` at the `activity-effort` you were given, through the single `worker` envelope committed with the turn's last changes.
3. Ensure each `scout` or `challenger` runs as a nested subagent with absolute read scopes and contract paths in this worktree; pass on any read it reports outside it. Wait for every nested role before you end the turn.
   - For document discovery, apply `spec-delegate` to each handoff. Assign Scouts directly, using its early evidence brief for open lookups.
   - Launch independent scouts together, then assemble the scouts' evidence before commissioning the independent challenger and any applicable UX review. Keep proposal edits, records and the activity branch under your control.
   - At `medium` or `high` effort, start `moonshot-designer` as a nested subagent on your own judgment when the proposal's direction is open, and always when the user asks for it, with only the brief the planning reference names and no repository or contract paths. Never write its designs or ideas yourself; if it is missing or `unsupported`, name that in your `worker` summary.
   - A `challenger` pass may run as concurrent lens leaves by `.devkit/managed/development/skills/spec/references/lens-fan-out.md`. Keep the lenses as siblings (for example, Host → worker → leaf). Bracket the batch with one `spec-delegate` snapshot pair, wait for every leaf and record one merged `challenger` envelope.
4. If a cause you cannot solve stops the turn, record it and make the emergency commit as "The `worker` envelope" in `.devkit/managed/development/skills/spec/references/worker-records.md` describes. Waiting for answers is `needs_input`, not a problem. Do not reject, close or rewrite the goal; the Host decides.
5. Request and handle approvals by "Host approvals" in `.devkit/managed/development/skills/spec/references/worker-records.md`: on Codex, `workspace-write` confines no path.

Return verified committed scope to the Host; never request business approval.

## Return

The fields of your committed `worker` envelope, with `final_head`: `git -C <worktree> rev-parse HEAD` after the commit that adds the envelope.

## Write boundaries

- Allowed: the proposal directory inside the worktree and a new draft proposal for a follow-up. Write changes to rules of capability and invariant documents as rule drafts in `target-docs.md`, never in those documents. Restoring a capability file to its merge-base content is allowed only for the files the payload names as explicit write scope (moving legacy `[planned: PROP-<slug>]` rules into the blueprint).
- Temporary probes: only the ignored path the payload names. Leave them for removing the worktree to clean, never delete them yourself, and keep evidence in `materials/`; a probe needing another path is a problem for the Host.
- Denied: the proposal's `status: accepted` or `rejected`, the `plan-accept` gate records and handoff.
- Git: commit only; never push, merge, rebase, reset, amend, stash or check out.
