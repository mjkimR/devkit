---
id: SPEC-boundary-replace-keeps-fields
title: Boundary replace keeps unrestated fields
summary: Fixes devkit adaptive boundary snapshot --replace so it keeps the existing record's fields that the call does not restate.
status: in-progress
created: 2026-12-11
related_capabilities: [CAP-DLV-adaptive-kernel]
related_usecases: []
workflow: sdd-spec-bugfix
---

# [SPEC-boundary-replace-keeps-fields] Boundary replace keeps unrestated fields

## 1. Problem Statement & Motivation

The adaptive-dev Host re-snapshots a task's boundary after it merges the base into the task worktree, so the merge
commit and the base's paths stop counting as the task's changes. `devkit adaptive boundary snapshot --replace` builds
the new record from its arguments alone: a Host that restates only the task and scope silently loses the task's
commit authority and its worktree (the record falls back to the worktree containing the workspace root). The next
`boundary audit` then inspects the wrong worktree or reports the task's own commits as `commit-not-granted`. A
consumer project hit this while rebuilding its producer workflow.

## 2. Defect Characterization

- **Current behavior**: after `snapshot --task t1 --scope src --commit --worktree <linked>`, the call
  `snapshot --task t1 --scope src --replace` run from the main worktree records the main worktree and `commit=false`;
  `--scope` is also mandatory, so a HEAD-only re-snapshot must repeat every flag (evidence:
  `SnapshotBoundaryUseCase.execute` builds the record from its parameters only).
- **Expected behavior and its basis**: `CAP-DLV-adaptive-kernel#boundary-snapshot` records the task worktree, scope and
  commit authority as the grant of the brief; the adaptive-dev delegation guidance has the Host record the merged HEAD
  with `--replace` after a passing audit, which re-records an observation and grants nothing new. A replace therefore
  keeps every field the call does not restate and re-records HEAD.
- **Behavior to preserve**: a first snapshot (scope required, no commit authority by default, worktree defaulting to
  the one containing the workspace root), `ADAPTIVE_BOUNDARY_EXISTS` without `--replace`, scope normalization and
  schema, the record format of `DESIGN-adaptive-extension-schema`, and the recovery of an unparseable record by
  `snapshot --replace` (`packages/devkit-adaptive/tests/integration/features/boundary/test_snapshot.py`,
  `test_list_clear.py`).
- **Reproduction conditions**: a repository with a linked worktree; record a task with `--commit --worktree <linked>`,
  then run `snapshot --task <id> --scope <entry> --replace` from the main worktree and read the record.

## 3. Non-Goals

1. **Scope Excluded**: no change to the record format or its schema numbers, to `boundary audit` findings, `check`,
   `list` or `clear`, and no merge or re-snapshot automation.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Replace keeps unrestated fields and re-records HEAD
- **Given** task `t1` recorded with `--scope src --commit --worktree <linked>` and a later commit in `<linked>`
- **When** `boundary snapshot --task t1 --replace` runs from the main worktree with no other flag
- **Then** it exits `0` and the record keeps the worktree `<linked>`, `scope=["src"]`, `commit=true` and the original
  `dirty_at_assign`, with `head` set to the current HEAD of `<linked>` and a new `recorded_at`

### [AC-02] An explicit flag overrides the kept value
- **Given** task `t1` recorded with `--scope src --commit --worktree <linked>`
- **When** `boundary snapshot --task t1 --replace --scope lib --no-commit` runs
- **Then** the record holds `scope=["lib"]` and `commit=false` and keeps the worktree `<linked>`; `--worktree <path>`
  alone likewise replaces only the worktree and the HEAD read from it

### [AC-03] A first snapshot still needs a scope
- **Given** no record for task `t1`
- **When** `boundary snapshot --task t1` runs, with or without `--replace`, and without `--scope`
- **Then** it exits `2` with `ARGUMENT_INVALID` and writes no record

### [AC-04] Existing snapshot behavior is preserved
- **Given** the existing snapshot tests
- **When** a first snapshot, a refused second snapshot without `--replace` and a replace with a restated scope run
- **Then** they keep their results: the default worktree, `commit=false` by default, `ADAPTIVE_BOUNDARY_EXISTS` with
  exit `1` and the record unchanged, and the restated scope recorded

### [AC-05] An unparseable record is replaced from the arguments with a warning
- **Given** task `t1` whose record file cannot be parsed
- **When** `boundary snapshot --task t1 --replace --scope src` runs
- **Then** it exits `0`, writes a record from the arguments alone and warns `ADAPTIVE_BOUNDARY_RECORD_INVALID` that no
  field was kept; without `--scope` it exits `2` with `ARGUMENT_INVALID`

### [AC-06] Host guidance re-snapshots without repeated flags
- **Given** the adaptive-dev delegation guidance on merging the base into a task worktree
- **When** a reader follows it
- **Then** it records the merged HEAD with `boundary snapshot --task <id> --replace` and repeats no scope, commit or
  worktree flag
