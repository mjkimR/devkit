---
id: SPEC-host-note-guidance
title: Guide Hosts through note corrections and recovery
summary: Show actionable input and lookup guidance, keep task-wide corrections consistent across notes and clarify recovery, partial restores and reminder removal in other checkouts.
status: in-progress
created: 2027-01-01
related_capabilities: [CAP-DIST-working-context, CAP-HARN-agent-guidance, CAP-HOST-lifecycle-observation]
related_usecases: [UC-route-development-intent]
workflow: sdd-spec-feature
---

# [SPEC-host-note-guidance] Guide Hosts through note corrections and recovery

## 1. Problem Statement & Motivation

**Purpose.** Help a long-running Host recover restrictions after context loss without remembering IDs,
guessing input types or retrying unsafe reads. An array in pending currently produces a correction
error even when no direction changes. One successful correction can leave other notes stale.

## 2. User Stories

- **US-1** As the Host in `UC-route-development-intent` steps 2s and 2r, I can recover the latest direction,
  correct each relevant note and recognize when the independent handoff must take over.
- **US-2** As a checkout owner I can verify removal of the optional cue even after receiving a changed receipt.

## 3. Non-Goals

**Scope Excluded**. Changes to inputs accepted, storage, authorization, note sharing, hook or sync
behavior, approvals, delegate workload and performance. Keep historical specs intact except the
two requested trailing blank lines.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Correct the actual bad input
- **Given** a valid Host request for bind or checkpoint under `CAP-DIST-working-context#initial-changes`
- **When** a change has an invalid type
- **Then** both help pages describe types and exit 2 reports ARGUMENT_INVALID with the known field and expected type, without input values, saved content or an unrelated correction hint. Pending and outstanding accept a nonblank string or null and evidence accepts an array of nonblank strings. Keep the correction triple, outstanding review, version and privacy checks.

### [AC-02] Recover without guessing
- **Given** the Host route in `CAP-HARN-agent-guidance#working-context-discovery` and `CAP-DIST-working-context#ambiguous-lookup`
- **When** the Host reads group or refresh help or a lookup fails
- **Then** identify the distinct thread and read access requirements and stop on sharing or uncertainty. Use the independent handoff for absent notes. For a name that may repeat, conditionally advise NAME with --task-id and an independently verified ID. Preserve CONTEXT_UNVERIFIED, exit 2, without revealing whether a candidate exists or prescribing blind confirmation.

### [AC-03] Preserve task-wide corrections
- **Given** optional personal notes under `ADR-host-working-notes` §4 and `CAP-HARN-agent-guidance#affected-assignments`
- **When** the user changes task-wide direction
- **Then** installed guidance calls for separate verified updates of each affected note, retaining restrictions, with uncovered work in the handoff. One checkpoint changes one note. No automatic delivery or propagation.

### [AC-04] Route the minimum safe read
- **Given** context loss or interruption under `UC-route-development-intent` step 2r
- **When** a Host follows installed guidance
- **Then** route directly to recovery with original evidence, authority, privacy, SDD or Adaptive verification and retry checks intact. Load writing and exception instructions only on their triggers. Delegate guidance stays unchanged. For a missing per-note lock, discovery and updates refuse while a separately confirmed read and stop preview can succeed. Unsafe existing locks still fail.

### [AC-05] Remove a reminder across checkouts
- **Given** receipt ownership under `CAP-HOST-lifecycle-observation` and a checkout with a local reminder
- **When** the owner removes it locally or pulls an already updated receipt
- **Then** document verification and safe removal in each case, preserving other groups. Demonstrate a stale group can survive sync and sync --check (exit 0). Stop on uncertain ownership.
