---
id: SPEC-unify-development-installation
title: Ship SDD and Adaptive in one optional development package and bundle
summary: Offer both development approaches together or neither. Preserve project defaults, explicit task selection and active work across the upgrade.
status: in-progress
created: 2026-12-23
related_capabilities: [CAP-DLV-adaptive-development, CAP-DIST-sync-and-transactions]
related_usecases: [UC-route-development-intent, UC-adopt-in-an-existing-repository]
workflow: sdd-spec-feature
---

# [SPEC-unify-development-installation] Ship SDD and Adaptive in one optional development package and bundle

## 1. Problem Statement & Motivation

Separate package and preset choices leave some teams unable to use a supported task selector.
Implement `ADR-paired-development-installation` while keeping `ADR-task-approach` resolution intact.

## 2. User Stories

- US-1. As a developer following `UC-route-development-intent`, I can use either entry on demand.
- US-2. As a maintainer following `UC-adopt-in-an-existing-repository`, I can preview, verify and undo adoption.

## 3. Non-Goals

Scope Excluded includes changing task defaults, lifecycle authority, backlog formats or workspace ownership,
automatic migration, modifying historical releases, or adding a new command or migration format.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] One optional owner
- **Given** a clean consumer with docs or harness
- **When** it adds devkit-development with optional search
- **Then** both command groups and each existing SDD provider resolve once, the spec version label survives, both import packages have one owner and the independent consumer works without the wheel.

### [AC-02] Explicit selection
- **Given** the wheel installed without selection
- **When** a project adopts development with core or all
- **Then** both complete asset sets appear together, with distinct implementers and templates, one routing pointer of at most 300 bytes and no single-approach preset. A second sync changes zero files.

### [AC-03] Independent tasks
- **Given** an unset, SDD or Adaptive default
- **When** an ordinary request, /spec or /adaptive-dev starts, then resumes across a default change
- **Then** ordinary requests inherit the original default (unset means SDD), explicit entries select only their respective approach, and resume retains that evidence. Only common and chosen context are required. Adaptive creates zero implicit SDD records and independent checks and bound SDD checks remain.

### [AC-04] Safe adoption
- **Given** absent, either single or combined legacy installs
- **When** a maintainer rehearses adoption and restoration
- **Then** absence stays absent, adopting projects gain both, and unresolved opt-outs, drift, mixed versions, unsafe paths, collisions or changed effective roles stop before live writes. Local edits survive reviewed mapping and a failed upgrade can restore original bytes, modes, selection, lock and work.

### [AC-05] Safe withdrawal
- **Given** both entries deployed and an edited projection
- **When** removal, host reconciliation and reinstall run
- **Then** receipt ownership ends for both, unchanged files disappear, ORPHAN_LEFT identifies the surviving edit and unrelated capabilities, overrides, workspaces and checkpoints survive.
