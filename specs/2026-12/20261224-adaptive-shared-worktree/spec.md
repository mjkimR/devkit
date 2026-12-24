---
id: SPEC-adaptive-shared-worktree
title: Concurrent adaptive writers in one worktree
summary: The adaptive Host runs implementers together in one worktree on disjoint paths, and the boundary audit attributes each changed path to the task whose scope covers it.
status: in_progress
created: 2026-12-24
related_capabilities: [CAP-DLV-adaptive-development, CAP-DLV-adaptive-kernel]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-shared-worktree] Concurrent adaptive writers in one worktree

## 1. Problem Statement & Motivation

The adaptive Host must give each concurrent writer a separate worktree, or run them one at a time. SDD waves and
`orchestrate` run several implementers in one worktree on disjoint paths. Adaptive development is therefore stricter than
SDD. The boundary audit adds to this: it reports the edits of another task in the same worktree as violations.

## 2. User Stories

- **US-1**: As an adaptive user, I want several implementers to work at once in one worktree on separate areas so that
  independent edits finish sooner without worktree setup and merges.

## 3. Non-Goals

1. **Scope Excluded**: Concurrent edits to one file.
2. **Scope Excluded**: A fixed list of tasks that need a separate worktree. The Host judges it.
3. **Scope Excluded**: Identifying which agent wrote a path.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Disjoint writers share a worktree
- **Given** writing tasks with disjoint scopes that the Host starts, with or without a request for leads
- **When** the Host dispatches direct writers for them
- **Then** it runs them together in one worktree
- **And** it runs tasks that share a file in sequence

### [AC-02] Shared worktree safety
- **Given** writers running together in one worktree
- **When** the Host briefs and collects them
- **Then** each has its own boundary record, stages and commits nothing and writes only its own paths
- **And** the Host commits nothing there until all have stopped, and audits every task before it commits or clears any
- **And** it may add another writer with a disjoint scope while others run

### [AC-03] Audit per task
- **Given** two tasks recorded in one worktree with disjoint scopes
- **When** `devkit adaptive boundary audit` or `plan --task` runs for one of them
- **Then** paths the other task changed inside its own scope since its snapshot are no finding and no change of this task
- **And** the audit lists them under the other task
- **And** a path no scope covers, or changed before the other task was recorded, stays a finding

### [AC-04] Separate worktrees by judgment
- **Given** concurrent writers whose work sharing would disturb, such as a lead that commits its own steps
- **When** the Host arranges them
- **Then** the guidance recommends a separate worktree and leaves the choice to the Host
- **And** no adaptive rule requires a separate worktree
