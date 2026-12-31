---
id: PROP-context-checkpoint-automation
title: Update working context from verified devkit operations
summary: Reduce repeated note-taking by recording verified task changes and prompting the Host when progress needs review.
status: draft
created_at: 2026-12-31
target_area: distribution/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
boundaries:
  owns:
    - distribution/
    - delivery/
    - host/
  excludes:
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
depends_on: [SPEC-working-context-host-only]
---

# [PROP-context-checkpoint-automation] Update working context from verified devkit operations

**Purpose.** The Host should spend less time copying facts that devkit already knows into working notes.
After a refresh the Host should see current progress alongside its own decisions and reasoning.

## 1. Background & Hypothesis

After a handoff, the Host might manually copy the assignment and evidence location into a checkpoint.
That copy can become stale. Start with repeated manual entries under `SPEC-working-context-host-only`.
Prefer looking up current facts during refresh when the source can already answer the question.
For example, `devkit workflow next` derives the current stage from exit checks
(`docs/behavior/capabilities/delivery/CAP-DLV-workflow-orchestration.md:19-22`).

## 2. Technical Spike Questions

- Which repeated entries cost the Host the most effort or most often disagree with the workflow record?
- Which operations can identify both the affected assignment and the confirmed change?
- On which hosts would a signal to review notes reduce omissions enough to justify its cost?

## 3. Proposed Design & Impact

1. Select a small set of useful changes from observed manual workflows. Candidates include a confirmed SDD
   handoff and an Adaptive boundary registration or release. Compare the value of saving a reference with
   deriving the fact on refresh. Leave read-only commands free of checkpoint writes.
2. After a successful change, use the same scoped update operation as manual checkpoints. Record only the
   affected facts and their source. Preserve agent decisions, corrections, rationale and next steps. A
   boundary release alone cannot establish that the work passed verification. Limit automatic writes
   to the current Host’s own notes. Never infer an assignment from a delegate command. Leave project handoffs and the selection of durable facts to the existing workflows.
3. Skip ambiguous targets and stale updates. Repeated events must not duplicate entries. If recording fails,
   distinguish the successful operation from the missing update so the agent can reconcile it manually.
4. Evaluate optional host signals separately. Where reliable, suggest reviewing a checkpoint after relevant
   activity. Never infer a correction from prompt arrival or success from tool activity. Keep manual updates
   available when signals are absent or disabled.

## Non-Goals

Exclude crash recovery, command replay, transcript capture, a general event system and automatic judgments
about user intent. Post-compaction refresh reminders remain separate.

## 4. Lifecycle & Retirement Criteria

Compare equivalent SDD and Adaptive tasks against manual checkpoints with current facts derived on
refresh. Keep an automatic write only where it reduces remaining manual work without losing decisions,
correct next actions or assignment isolation. Count entries and measure time spent recording, reviewing
and repairing notes. Report stale facts, review prompts, token use and total elapsed time including hooks.

Exercise failed commands, repeated and delayed events, simultaneous assignments, a manual edit between
updates and an unavailable hook. Verify that no stale event overwrites newer work, that unrelated contexts
stay unchanged and that the Host can still checkpoint and refresh manually.
