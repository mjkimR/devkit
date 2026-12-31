---
id: PROP-agent-working-context
title: Recover each agent’s task notes after compaction
summary: Let each agent recover its own decisions, evidence and next action without remembering a task ID.
status: draft
created_at: 2026-12-31
target_area: distribution/
priority: high
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - distribution/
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

A task ID stored only in the compacted conversation can disappear along with the reason for the next action.
A local Host and child probe observed distinct `CODEX_THREAD_ID` values and a shared `CODEX_SESSION_ID`,
consistent with [Codex 0.180 session setup](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/session/session.rs#L700-L708).
The probe did not exercise compaction.

## 2. Technical Spike Questions

- Which native identity survives manual and automatic compaction while distinguishing concurrent children?
- How can a reused thread distinguish a fresh assignment from an interrupted one?
- Can Claude Code expose reliable child identity to the command? Its [environment variables](https://code.claude.com/docs/en/env-vars)
  alone do not establish that `CLAUDE_CODE_SESSION_ID` distinguishes children. Verify this or require explicit assignment.

## 3. Proposed Design & Impact

Start with manual Codex recovery alongside `CAP-DIST-context-and-playbooks`. Keep the original project
and task evidence. A task holds the shared goal, decisions and constraints. Start with one working context
under the task. It groups assignments, each with an explicit role, scope, completion condition and private
checkpoint. The Host tracks pending decisions and permitted reports. A delegate sees only applicable shared
instructions and its own progress.

1. Discover native identity during `devkit get-context development` or an equivalent early step. Confirm the
   binding at verified intake or delegation. Guidance loading alone cannot select, create or resume a task
   (see `docs/behavior/capabilities/distribution/CAP-DIST-context-and-playbooks.md:129-133`).
   Use `CODEX_THREAD_ID` for Codex children. Exclude process IDs and shared session IDs as sole selectors.
   Repeated loads preserve the binding and checkpoint.
2. Use `devkit context checkpoint` for transient progress, unresolved questions, next action and evidence
   references. Record applicable user corrections at their source. Link existing workflow records instead
   of copying histories. Encourage agents to checkpoint after important decisions or corrections, when
   delegating long work, before switching contexts and when a finding changes the next step.
3. On `devkit context refresh` without arguments, resolve the caller and assemble current instructions,
   relevant decisions, outstanding work and the next action. Keep detailed evidence available on demand.
   Never truncate a correction or hide a conflict to meet a token target. Withhold notes on stale, missing
   or ambiguous bindings. Require explicit reassignment where native identity cannot be verified.
4. Verify the original request and authoritative workflow evidence before acting. Notes grant no approvals.
   Retire the assignment binding on completion or replacement. A reused thread cannot inherit old work.

Keep checkpoint validation and updates independent of CLI argument parsing. A future devkit operation
should be able to update selected facts through the same assignment checks while preserving unrelated
agent notes. Only explicit checkpoint commands initiate these updates in this draft.

### After an unexpected exit

Reuse the ordinary resume path. A returning Host with a valid binding can refresh directly. In a new thread,
use the original task evidence to identify unfinished work. Where available, `devkit context list` from
`PROP-context-selection` can help locate a candidate. Verify ownership and explicitly reconnect before
reading private notes. An open context alone does not prove the previous agent stopped.

Compare any surviving checkpoint with Git history, local changes, actual files and the current SDD stage
or Adaptive work record. Continue from verified progress. If notes are missing or behind, reconstruct what
can be established from those sources and surface unresolved gaps before repeating uncertain work.

## Non-Goals

Leave named context selection, ordering of corrections across assignments and reminders to separate drafts.
Exclude permanent conversation archives and changes to workflow authority. No automatic checkpointing on
commands or hooks, crash detection, heartbeat, action journal, automatic takeover or replay. Recovery of
unsaved progress and prevention of duplicate effects are outside this scope.

## 4. Lifecycle & Retirement Criteria

Demonstrate recovery through real manual and automatic compaction with a Host and concurrent children.
Check that a corrected decision survives and each agent resumes its own next action.
Exercise thread reuse, concurrent projects, missing identity, stale checkpoints, closed tasks and conflicting
workflow evidence. Verify isolation without a reminder installed.

As a secondary scenario, save a checkpoint, edit a file and exit without another save. In a fresh thread,
verify the task and inspect the edit before choosing the next step. Repeat without the checkpoint and
confirm the Host can use ordinary workflow evidence without inferring completion from missing notes.
