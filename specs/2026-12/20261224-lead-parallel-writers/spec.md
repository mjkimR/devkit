---
id: SPEC-lead-parallel-writers
title: Concurrent writers inside a lead
summary: An adaptive lead runs writing subagents together in its one worktree when their write paths are disjoint, instead of one at a time.
status: in-progress
created: 2026-12-24
related_capabilities: [CAP-DLV-adaptive-development]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-lead-parallel-writers] Concurrent writers inside a lead

## 1. Problem Statement & Motivation

An adaptive lead runs its writing subagents one at a time, even when they edit unrelated files. A user who asks for
leads wants parallel implementation, and `orchestrate` already runs writers together on disjoint paths in one worktree.
The limit removes most of the benefit of a lead for a task with several independent edits.

## 2. User Stories

- **US-1**: As a user who asks for leads, I want each lead to run several implementers at once on separate parts of its
  task so that the task finishes sooner.

## 3. Non-Goals

1. **Scope Excluded**: Writers that the Host starts directly. They keep separate worktrees, because the boundary audit
   reads one worktree per recorded task.
2. **Scope Excluded**: Concurrent edits to one file.
3. **Scope Excluded**: Changes to `orchestrate`, which already allows this.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Disjoint parts run together
- **Given** an adaptive lead whose parts have disjoint write paths and no unsettled shared interface
- **When** it dispatches writing subagents
- **Then** it runs them together in its one worktree
- **And** it runs parts that share a file in sequence

### [AC-02] Shared worktree safety
- **Given** writing subagents running together in a lead's worktree
- **When** the lead briefs and collects them
- **Then** each has its exact write paths, stages and commits nothing, runs no command that writes outside its paths and
  checks only its own paths
- **And** the lead writes nothing while they run
- **And** once they stop, the lead confirms that HEAD and the index are unchanged and compares actual changed paths with assigned paths before it runs the combined checks
  or commits

### [AC-03] Host writers unchanged
- **Given** concurrent writers that the Host starts directly, leads included
- **When** the Host dispatches them
- **Then** each owns a separate worktree and boundary record
