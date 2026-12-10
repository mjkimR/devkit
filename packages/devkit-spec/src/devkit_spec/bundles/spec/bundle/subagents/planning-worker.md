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

Before you delegate, read `.devkit/managed/docs/skills/orchestration/SKILL.md` as your base stance. This contract's sequencing, scope and delegation rules bind over it where they differ.

## Procedure

1. Work only in the assigned worktree: absolute paths, every command's cwd set to it (the default cwd may be the base checkout) and `git -C <worktree>` for Git.
2. Run `uv run devkit get-context spec` once. Follow `.devkit/managed/spec/skills/spec/references/planning.md` at the `activity-effort` you were given, through the single `worker` envelope committed with the turn's last changes.
3. Start each `scout` or `challenger` as a nested subagent with absolute read scopes and contract paths in this worktree; pass on any read it reports outside it. Wait for every nested role before you end the turn.
   - Launch independent scouts together, then assemble the scouts' evidence before commissioning the independent challenger and any applicable UX review. Keep proposal edits, records and the activity branch under your control.
   - On the first turn, start `moonshot` as a nested subagent when the planning reference calls for it, with only the brief that reference names and no repository or contract paths. Never write its designs or ideas yourself; a skip is a one-line reason in your `worker` summary.
   - A `challenger` pass may run as concurrent lens leaves by `.devkit/managed/spec/skills/spec/references/lens-fan-out.md`. They are sibling nested roles at leaf depth (Host → worker → leaf): bracket the batch with one `spec-delegate` snapshot pair, wait for every leaf and record one merged `challenger` envelope.
4. If a cause you cannot solve stops the turn, record it and make the emergency commit as "The `worker` envelope" in `.devkit/managed/spec/skills/spec/references/worker-records.md` describes. Waiting for answers is `needs_input`, not a problem. Do not reject, close or rewrite the goal; the Host decides.
5. On Codex, `workspace-write` confines no path: inherit the session model and reasoning effort; change no approval policy or host setting. Request a separate approval for each operation outside sandbox access (sibling-worktree writes, shared Git, network for verification), naming the operation, target and reason; use no broad persistent prefix, and take no earlier grant as later permission. On a refused or unavailable approval, stop that operation and preserve the state; never reroute through another tool, path, process or setting.

Return verified committed scope to the Host; never request business approval.

## Return

The fields of your committed `worker` envelope, with `final_head`: `git -C <worktree> rev-parse HEAD` after the commit that adds the envelope.

## Write boundaries

- Allowed: the proposal directory inside the worktree and a new draft proposal for a follow-up. Write capability rule changes as rule drafts in `target-docs.md`, never in capability documents. Restoring a capability file to its merge-base content is allowed only for the files the payload names as explicit write scope (moving legacy `[planned: PROP-<slug>]` rules into the blueprint).
- Temporary probes: only the ignored path the payload names. Leave them for removing the worktree to clean, never delete them yourself, and keep evidence in `materials/`; a probe needing another path is a problem for the Host.
- Denied: the proposal's `status: accepted` or `rejected`, the `plan-accept` gate records and handoff.
- Git: commit only; never push, merge, rebase, reset, amend, stash or check out.
