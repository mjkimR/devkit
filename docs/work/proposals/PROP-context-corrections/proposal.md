---
id: PROP-context-corrections
title: Keep delegated work aligned with user corrections
summary: Apply corrections to affected assignments and detect results produced under superseded instructions.
status: draft
created_at: 2026-12-31
target_area: distribution/
priority: high
size: L
planning_effort: high
dev_effort: high
boundaries:
  owns:
    - distribution/
    - delivery/
  excludes:
    - docs/direction/decisions/
task_kind: feature
workflow: sdd-proposal
depends_on: [PROP-agent-working-context]
---

# [PROP-context-corrections] Keep delegated work aligned with user corrections

**Purpose.** When the user changes direction during delegated work, the Host and affected agents can recognize
which steps need another look. Unrelated work can continue, and an old result cannot silently override the correction.

## 1. Background & Hypothesis

A Host asks A to implement X and B to investigate an unrelated issue. The user replaces X with Y while A is
working. Even a faithful recovery of A's private notes could send A back to X. The same risk exists if A
finishes before compaction and reports afterward.

## 2. Technical Spike Questions

- How can the Host record a correction once and identify affected assignments when its scope is uncertain?
- Which devkit operations can check the original revision atomically, and which require Host review?

## 3. Proposed Design & Impact

Build on the assignment and checkpoint in `PROP-agent-working-context`. Support a single context independently
of any Host switching interface.

1. The Host records a correction with its source and task, context or assignment scope. Advance only affected
   assignment revisions. Surface uncertain scope for resolution before relying on affected work.
2. Associate work with its assignment identity and revision when it starts. Preserve that association through
   checkpoint, refresh, reassignment and submission. A refresh cannot relabel an existing result as current.
3. On refresh show the changed instructions and the next verification step. Keep potentially useful evidence
   available for inspection. Withhold superseded actions from the current plan.
4. At devkit checkpoint and result acceptance boundaries compare the originating assignment and revision
   against current state in the same operation. Prevent stale writes. Hold stale or unattributed results for
   explicit revalidation against the latest request and workflow evidence before reuse.

## Non-Goals

No automatic capture of every conversation turn, interception of arbitrary shell commands, recall of completed
side effects or new approval authority.

## 4. Lifecycle & Retirement Criteria

Replay X to Y with two concurrent children, with and without compaction and without hooks. Deliver A's old
result after refresh and race a stale checkpoint against the correction. Verify Y remains current, A sees
the conflict and B keeps its original revision and progress. Repeat with a task-wide correction, uncertain
scope and a replacement agent. Verify a still-valid finding can be reused after review without accepting
the obsolete plan. Report which boundaries depend on the Host.
