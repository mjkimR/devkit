---
id: SPEC-working-context-host-only
title: Keep long-task notes with the Host
summary: Let the Host recover decisions and open work after compaction without asking delegates to manage notes.
status: in-progress
created: 2026-12-31
related_capabilities: [CAP-DIST-working-context, CAP-HARN-agent-guidance, CAP-HOST-lifecycle-observation]
related_usecases: [UC-route-development-intent]
workflow: sdd-spec-feature
---

# [SPEC-working-context-host-only] Keep long-task notes with the Host

## 1. Problem Statement & Motivation

The coordinator loses decisions over a long run. Managing one record per delegate adds work on every dispatch and cleanup. A fresh brief already lets a delegate restart.

## 2. User Stories

- **US-1** As Host I want my next check and open assignments after compaction, even if I forgot all IDs.
- **US-2** As a delegate I want to work from my brief without learning a note protocol.

## 3. Non-Goals

**Scope Excluded** Automatic checkpoints, automatic recovery across threads, role authentication, workspace replication and changes to task selection.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Find the current decision

- **Given** a Host with two local notes and an affected delegation
- **When** it saves a user correction, loses task identifiers and runs bare refresh
- **Then** the same checkout and thread return the current check and outstanding work, with bounded summaries, filters and detail. The Host verifies original evidence before acting.

### [AC-02] Only manage personal notes

- **Given** an active task and a distinct Host thread
- **When** the Host binds, checkpoints or retires one note
- **Then** Git and the environment supply the location and caller. Writes check the explicit task and key, matching ownership and current version. Stale updates cannot revive retired work. No child binding, correction or replacement interface remains.

### [AC-03] Preserve private state

- **Given** prior Host and delegate records or an uncertain identity
- **When** a caller inspects or changes a note
- **Then** existing Host records retain their read restrictions. No delegate data is returned or repurposed. Missing or held identities reveal no note. Independent tasks remain usable.

### [AC-04] Delegate without a notebook

- **Given** a long SDD or Adaptive task with a delayed result
- **When** a delegate resumes or a user changes direction
- **Then** normal briefs, notification and independent result checks work without note management. Optional compact cues address only the Host. Handoffs remain independent and removing a child checkout requires no note procedure.
