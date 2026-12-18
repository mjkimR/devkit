---
id: SPEC-task-approach-policy
title: Resolve one development approach per task
summary: Keep the shared development approach as the default and let a new task choose explicitly. Give agents and commands the same answer across delegation, concurrent work and resumption.
status: in-progress
created: 2026-12-18
related_capabilities: [CAP-DIST-sync-and-transactions]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-task-approach-policy] Resolve one development approach per task

## 1. Problem Statement & Motivation

A checkout can host simultaneous requests. Changing project policy to run one experiment alters what other
work inherits. Rereading policy at every handoff can switch the approach of an active request.
`ADR-task-approach` separates the choice for one request from project policy.
A task spans intake through completion, including retries, batches, delegation and Planning handoff.

## 2. User Stories

- **US-1** As a Host I want to choose or inherit an approach once and inspect its origin across checkouts.
- **US-2** As a delegate I want an error when I cannot establish the original choice for live work.

## 3. Non-Goals

**Scope Excluded**. No registry, authentication, workflow routing, adoption, package activation,
mutation authority, publication, history migration or changes to existing policy readers.
The Host assigns one fresh nonsecret ID, keeps the first result before dispatch and retires it on completion.
Callers establish project, request and active status independently and supply all attributable evidence.
The resolver cannot detect omissions or simultaneous intake under a reused ID.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] New task
- **Given** unset, shared SDD or shared adaptive policy
- **When** a Host starts an identified task ordinarily or with `/spec` or `/adaptive-dev`
- **Then** all nine cases exit 0 with project approach and source plus the task ID, approach and origin.
  Ordinary intake copies the project value and source. Each selector maps to its approach and remains the origin.

### [AC-02] Concurrent work
- **Given** opposite choices in one checkout without Units
- **When** callers delegate and resume both in fresh processes and another checkout across valid policy changes
- **Then** active matching evidence returns the same task objects, even with repeated identical copies.
  The displayed project and a third ordinary intake reflect the current checkout.

### [AC-03] Unresolved continuation
- **Given** a well-formed continuation
- **When** identity, state or evidence is absent, state is inactive, evidence is empty or differs in any field,
  the expected ID differs or either selector accompanies it
- **Then** exit 2 with `TASK_APPROACH_UNRESOLVED` and recovery guidance. Return no choice until corrected.

### [AC-04] Pre-selection work
- **Given** a live task predating selection with an attributable record or confirmation of its historical approach
- **When** the Host supplies either established value as `legacy-record` or `legacy-confirmed`
- **Then** retain it through follow-up. Absent or conflicting evidence gives `TASK_APPROACH_UNRESOLVED` (exit 2).

### [AC-05] Project independence
- **Given** invalid shared development policy or forbidden local policy
- **When** resolution receives intake, continuation or malformed data
- **Then** report `DEVELOPMENT_CONFIG_INVALID` or `CONFIG_LOCAL_KEY_FORBIDDEN` first (exit 2).
  All calls preserve file bytes, project inspection and committed snapshot semantics.

### [AC-06] Request and response integrity
- **Given** valid checkout policy
- **When** stdin or a library request violates the closed schema in `PLAN-task-approach-policy`
- **Then** return `ARGUMENT_INVALID` before continuity checks, including duplicate JSON keys and impossible pairs.
  Emit one JSON object on stdout for success or advisory failure (exit 2), without raw error input or file creation.
