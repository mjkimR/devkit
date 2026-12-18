---
id: SPEC-adaptive-task-entry
title: Run an explicit adaptive task in an SDD project
summary: Let users start, resume and finish one adaptive task while the project continues to default to SDD. Keep project checks and existing SDD obligations intact.
status: in-progress
created: 2026-12-18
depends_on:
  - SPEC-task-approach-policy
related_capabilities: [CAP-DLV-adaptive-development, CAP-DIST-sync-and-transactions]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-task-entry] Run an explicit adaptive task in an SDD project

## 1. Problem Statement & Motivation

The adaptive skill blocks an explicit request when the shared default is SDD.
The [entry evidence](../../../docs/materials/2026-12/20261218-adaptive-task-entry/entry.md) shows that
the shared resolver already distinguishes the task from the default. Apply `ADR-task-approach`
to `UC-advance-an-idea` through completion.

## 2. User Stories

- **US-1** As a developer I want to try `/adaptive-dev Cut test time in half without losing coverage`
  while a separate feature follows SDD.
- **US-2** As the returning Host I want to resume the same request after a pause without taking over
  another request or discarding a failed attempt's useful evidence.

## 3. Non-Goals

**Scope Excluded**. No project migration, implicit setup, SDD routing or handoff, baseline adoption,
history conversion, task registry, resolver change, feature edge or change to parallelism or trial policy.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Explicit and ordinary intake

- **Given** the installed adaptive entry without devkit-spec and an unset, SDD or adaptive default
- **When** the Host resolves a new explicit request followed by ordinary intake
- **Then** both exit 0. The first task has approach adaptive-dev and origin /adaptive-dev. The second
  inherits the project's approach and source. Configuration bytes stay identical.

### [AC-02] Resume and finish

- **Given** an active task retained with its goal, project and working source in In flight
- **When** a delegated experiment pauses and resumes after a commit and a valid policy change
- **Then** every assignment, batch and repair uses the original task ID, approach and origin.
  Check actual Git and ownership, repeat affected checks, retain the reference through final failure
  and pursue the original goal within authority. Verify the landed result and report representative
  evidence and gaps. Completion retires the ID and a finished continuation exits 2.

### [AC-03] Coexistence

- **Given** both workflows and concurrent SDD work
- **When** a separate adaptive task runs
- **Then** no adaptive Unit, approval or envelope appears. SDD approvals and bound artifact checks
  still apply. Project or document failures prevent a green adaptive result.

### [AC-04] Refuse a switch or invalid evidence

- **Given** live SDD work even before a Unit, mismatched project, checkout or assignment, competing
  context ownership, repeated selector, missing or conflicting evidence, unknown state or invalid policy
- **When** adaptive continuation or a shared write is requested
- **Then** the Host stops before effects, preserving file bytes, index and refs. Report policy errors
  first. Distinguish exit 2 for invalid input or unresolved continuity from exit 0 for an SDD task.
  Recover original evidence or use a separate request. Only attributable pre-selection work may use
  legacy origins.
