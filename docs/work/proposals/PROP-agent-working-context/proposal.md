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
remembering a task ID. Assumed: Recovery should prevent an agent from resuming another assignment or
repeating work the user corrected.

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

Assumed: Start with a manual Codex workflow alongside `CAP-DIST-context-and-playbooks`.

1. During `devkit get-context development` or an equivalent early step, associate the active project and
   assignment with the agent's native identity. Automatic Codex child binding requires `CODEX_THREAD_ID`
   because children share the session ID. Avoid process IDs. Record each delegated role and scope explicitly.
   Repeated `get-context` calls preserve the binding and checkpoint.
2. Let each agent checkpoint its own transient notes in devkit. Capture decisions, user corrections, work
   in flight, the next action and references to evidence.
3. Let Host and child run `devkit context refresh` without arguments. If identity is missing, stale or ambiguous,
   withhold notes and request explicit reassignment. Verify recovered evidence against the original request
   and authoritative workflow records before acting. Notes grant no approvals.
4. Let each agent close its assignment so a later task cannot inherit its notes.

## Non-Goals

Automatic reminders, permanent conversation archives and changes to workflow authority are outside this draft.

## 4. Lifecycle & Retirement Criteria

Demonstrate recovery through real manual and automatic compaction with a Host and concurrent children.
Check that a corrected decision survives and each agent resumes its own next action.
Exercise thread reuse, concurrent projects, missing identity, stale checkpoints, closed tasks and conflicting
workflow evidence. Verify isolation without a reminder installed.
