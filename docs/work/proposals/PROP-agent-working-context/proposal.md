---
id: PROP-agent-working-context
title: Recover each agent’s task notes after compaction
summary: Let each agent recover its own decisions, evidence and next action without remembering a task ID.
status: reviewing
created_at: 2026-12-31
target_area: distribution/
priority: high
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - distribution/
    - delivery/
  excludes:
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-agent-working-context] Recover each agent’s task notes after compaction

**Purpose.** After compaction, the Host and each delegated agent can recover their own task notes without
remembering a task ID. Recovery should prevent an agent from resuming another assignment or
repeating work the user corrected. After a forced quit, surviving notes can help a Host reconstruct
unfinished work even if recent progress was never recorded.

## 1. Background & Hypothesis

A local Codex Host and child probe observed distinct `CODEX_THREAD_ID` values and a shared
`CODEX_SESSION_ID`. It did not exercise compaction. Codex 0.180 distinguishes
[thread identity](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/session/session.rs#L732-L740)
from [inherited session identity](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/session/session.rs#L1095-L1111).

A reported Claude Code 2.1.358 probe found the same `CLAUDE_CODE_SESSION_ID` for the Host and child.
The [hook input](https://code.claude.com/docs/en/hooks#common-input-fields) can identify a child.
Whether the [shell environment](https://code.claude.com/docs/en/env-vars) exposes that identity remains unverified.

## 2. Technical Spike Questions

- Which caller identities survive manual and automatic compaction and distinguish concurrent children?
  Can the agent discover how to recover if it also forgets the assignment name?
- Can a sandboxed child in a linked worktree read its brief and save permitted updates?
  Compare checkout-local storage with the common Git directory before choosing a path.
- How can a returning agent distinguish an interrupted assignment from a reused thread?

## 3. Proposed Design & Impact

### Record only what the agent needs to resume

Keep working notes optional and local. Preserve the ledger-free workflow in `ADR-adaptive-kernel-recast`
§4 and Host discretion in `ADR-adaptive-host-discretion`. Notes confer no ownership, write authority,
approval or evidence of completion. Deleting them leaves the ordinary workflow usable.

1. Start with one working context per task. At verified intake or delegation, bind a stable assignment
   identity to the project, original task evidence and caller. The Host gives the delegate a readable
   name, scope, completion condition and recovery instructions. Keep a brief and permitted reports for
   read-only delegates. They can repeat missing investigation without writing a checkpoint.
2. Discover native identity during `devkit get-context development` or an equivalent early step.
   Loading guidance alone cannot select, create or resume work
   (`packages/devkit-development/src/devkit_spec/bundles/development/bundle/context/sdd.md:3-10,32-42`).
   Prefer a verified `CODEX_THREAD_ID` binding on Codex. A PID, shared session ID or name alone cannot
   establish ownership. Repeated loads leave notes and bindings unchanged.
3. Use `devkit context checkpoint` for progress, rationale, open questions, the next action and evidence
   links. The Host tracks outstanding decisions and assignments. Record a correction once at its source.
   If it exists only in conversation, save the corrected instruction and its scope in the task notes.
   Checkpoint when a decision changes the next action, before leaving long work or when delegating it.
4. After context loss, development guidance directs assigned agents to run `devkit context refresh`.
   Resolve the caller without arguments when the binding is verified. Otherwise withhold private notes
   and ask the Host to confirm or reissue the assignment. A supplied name can locate a candidate.
   Return applicable instructions, pending work and the caller's next step. Keep evidence available on
   demand. If a correction conflicts with an old action, show the correction and what to verify next.
   Omit the superseded action. Keep siblings' private progress out of the response.
5. Verify the request and current workflow evidence before acting. The Host compares incoming reports
   with the latest instruction before reuse. Retire bindings on completion or replacement.

### Keep handoffs independent of local notes

Link to SDD proposals and specs for durable work records. In Adaptive, keep `.devkit/adaptive-dev.md`
as the project handoff record under `CAP-DLV-adaptive-development`. At pause, handoff, failure checkpoints
and landed changes affecting later sessions, preserve the facts needed to resume, including unfinished
work, source, ownership, local changes, next actions and how to run and verify. Keep durable decisions
and rationale in project documents and link them. A handoff must remain usable without local notes.
Avoid copying investigation history or synchronizing every checkpoint
(`.agents/skills/adaptive-dev/references/current-context.md:3-27,52-58`).

### Storage and updates

Check workspace-relative `.devkit/transient/` against the cross-worktree requirement
(`packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/workspace.py:39-46`).
Evaluate the common Git directory used by Adaptive boundaries
(`packages/devkit-development/src/devkit_adaptive/features/boundary/repositories/records.py:25-30`).
Isolate repositories, tasks and assignments. Exclude secrets and personal data. Save updates atomically
and preserve concurrent changes to unrelated notes. Clean up retired notes after retaining needed findings
and handoff facts. Keep validation and scoped updates independent of CLI parsing so later callers can reuse
them. Only explicit checkpoint commands update progress in this draft.

### After an unexpected exit

With a valid binding, refresh normally. In a fresh thread, verify original task evidence and ownership
before explicitly reconnecting. An open note cannot prove the old agent stopped. On confirmed replacement,
reject writes from the old binding. Compare surviving notes with Git history, local edits, files and workflow
records. Reconstruct missing progress where possible and flag uncertainty before repeating an action.

## Non-Goals

Leave multiple named contexts, cross-assignment correction handling and hook reminders to separate drafts.
Exclude a shared assignment ledger, transcript archives, automatic updates, crash detection, heartbeat,
takeover, replay and guarantees about unsaved progress or duplicate effects.

## 4. Lifecycle & Retirement Criteria

Exercise real manual and automatic compaction with a Host and concurrent children, including a read-only
reviewer and a worker in a linked worktree. With hooks disabled and no evaluator prompt, observe recovery
before the first consequential action. Verify that a conversation-only correction replaces a conflicting
private next step. Check outstanding work, isolation and unchanged reviewer permissions.

Repeat with missing identity, thread reuse, concurrent projects, conflicting evidence and simultaneous
updates. Check that a closed assignment releases no notes. Save a checkpoint, edit a file on disk and
exit without another checkpoint. Reconnect explicitly, inspect the edit before retrying and reject a
delayed write from the prior binding. Repeat without notes. Verify an SDD and an Adaptive handoff from
another checkout using only persistent records and available sources.
