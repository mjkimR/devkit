---
id: SPEC-adaptive-shared-worktree
title: Host discretion over adaptive orchestration
summary: The adaptive Host chooses its own patterns, subagents, worktrees and checks within four fixed limits, conflicting decisions are retired, and the boundary commands audit tasks of one worktree apart.
status: in_progress
created: 2026-12-24
related_capabilities: [CAP-DLV-adaptive-development, CAP-DLV-adaptive-kernel]
related_usecases: [UC-advance-an-idea, UC-extend-adaptive-development]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-shared-worktree] Host discretion over adaptive orchestration

## 1. Problem Statement & Motivation

Adaptive development prescribes how the Host works: worktrees per writer, roles that never delegate, records and briefs
for each task, fixed check passes for every batch and independent reproduction of trials. Some of this is stricter than
SDD. The user wants the Host to reach the goal freely, with a fixed limit only where breaking it surely wastes work,
such as several agents editing one file at once. They also want that direction recorded and every conflicting decision
retired.

## 2. User Stories

- **US-1**: As an adaptive user, I want the Host to combine orchestration patterns, subagents and worktrees freely so
  that it reaches my goal without process the task does not need.
- **US-2**: As a maintainer, I want the direction fixed in one decision so that strict rules do not return one by one.

## 3. Non-Goals

1. **Scope Excluded**: `orchestrate` and SDD, whose limits stay as they are. Only the shared `role-worker` text lets an
   assignment permit deeper delegation.
2. **Scope Excluded**: The user's goal, constraints and permissions, task attribution, truthful reports and the
   project's own required verification. They limit what the Host may do, not how it works.
3. **Scope Excluded**: Removing the `boundary` and `plan` commands. They become optional aids.
4. **Scope Excluded**: Identifying which agent wrote a path.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The Host chooses its orchestration
- **Given** an adaptive task
- **When** the Host reads the adaptive guidance
- **Then** it may choose the pattern, the subagents and their nesting, the worktrees, records, reviews and order of work
- **And** no adaptive text requires a particular one, while a pattern the user names is used

### [AC-02] Four fixed limits
- **Given** the adaptive guidance
- **When** the Host delegates
- **Then** the only fixed limits are one agent at a time per file in a worktree, one committer per shared worktree after
  the others stop, no loss of unfinished work and no authority beyond the user's
- **And** a test fails when a fifth limit is added

### [AC-03] Boundary commands per worktree
- **Given** two tasks recorded in one worktree
- **When** `boundary audit` or `plan --task` runs for one of them
- **Then** a path the other task changed inside its own scope since its snapshot, an undone edit included, is no finding
  and no change of this task, and the audit lists it under the other task
- **And** a path no scope covers, or changed before the other task was recorded, stays a finding
- **And** `boundary check` reports overlapping scopes only within one worktree

### [AC-04] The direction is decided once
- **Given** the decision records
- **When** a reader looks for the adaptive orchestration rules
- **Then** one accepted decision states the direction and when a new fixed limit is justified
- **And** each decision it contradicts is superseded, in whole or by named clause

### [AC-05] Landing stays honest
- **Given** content ready to land
- **When** the project's required verification, declared extension checks included, fails on it
- **Then** it lands only when the user accepts the failure, and the report says so
