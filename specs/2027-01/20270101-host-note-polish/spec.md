---
id: SPEC-host-note-polish
title: Keep Host notes easy to start, recover and retire safely
summary: Capture useful work at first bind, preserve valid constraints on correction, make recovery concise and retire only a verified handoff version. Cover retained checkouts, moves and upgrade conflicts.
status: in-progress
created: 2027-01-01
related_capabilities: [CAP-DIST-working-context, CAP-HARN-agent-guidance]
related_usecases: [UC-route-development-intent]
workflow: sdd-spec-feature
---

# [SPEC-host-note-polish] Keep Host notes easy to start, recover and retire safely

## 1. Problem Statement & Motivation

**Purpose.** Help the Host recover the right long-running decisions cheaply after compaction.
A second save can be interrupted, a correction can omit a live constraint, and preview can observe
a later version than the handoff preserves. Delegates should need only their brief.

## 2. User Stories

- **US-1** As Host, I can bind useful work once and recover the current direction without remembering an ID.
- **US-2** As Host, I can carry a verified handoff across worktrees and retire only what I preserved.
- **US-3** As maintainer, I can prepare for a move or upgrade without claiming another assignment.

These stories refine `UC-route-development-intent` steps 2r and 2s.

## 3. Non-Goals

**Scope Excluded**. Delegate notes, automatic checkpointing or text analysis, a new store or runtime,
new required inputs, workflow changes and dependency edges. Keep the agent loop outside devkit
(global/intent/agent-runtime-ownership §Priority). Keep notes optional and private.

## 4. Acceptance Criteria & Behavioral Contracts

The user in this task settled the following nine refinements. Keep `ADR-host-working-notes` §4
and both approaches' independent evidence checks throughout. Wording and internal implementation remain open.

### [AC-01] Retire exactly the preserved version

- **Given** a Host stops and drains work and independently verifies a handoff for generation G revision 1
- **When** a delayed revision 2 arrives before any preview
- **Then** retiring G/1 returns CONTEXT_STALE (2) and retains G/2. Guidance requires rechecking and preserving changes before retry. Only a lost version warrants preview, which alone never permits deletion.

### [AC-02] Replace the complete direction

- **Given** two corrections with a surviving constraint, reason and question
- **When** the Host supplies the full current instruction and rationale, restates open questions and reviews next_action and outstanding work
- **Then** refresh shows the second snapshot with those constraints and no obsolete direction. Omitted pending clears and an unreviewed existing outstanding field blocks correction with ARGUMENT_INVALID (2).

### [AC-03] Retain the Host checkout

- **Given** direct Host work in a temporary Git worktree
- **When** bind, refresh and retire use --workspace-root pointing at the verified retained checkout
- **Then** each succeeds there (0), bare refresh works there alone and a child checkout needs no note cleanup.

### [AC-04] Finish a page

- **Given** multiple summaries
- **When** paging at early, final, partial and empty offsets
- **Then** more_decisions equals whether page.next is non-null.

### [AC-05] Capture work at bind

- **Given** a new Host assignment
- **When** bind includes optional changes such as progress and next_action
- **Then** checkpoint validation applies and one write returns revision 0. Invalid changes return ARGUMENT_INVALID (2) without creating a note.

### [AC-06] Default a name

- **Given** a valid assignment
- **When** name is omitted
- **Then** bind uses assignment, still rejects duplicate task names with CONTEXT_UNVERIFIED (2) and rejects explicit invalid names with ARGUMENT_INVALID (2).

### [AC-07] Recover compact reminders

- **Given** saved progress and a corrected instruction
- **When** the Host refreshes without input
- **Then** each summary shows direction once and hints at --detail without revealing progress. Keep independent verification, five rows, 120-character clipping, detail and explicit evidence.

### [AC-08] Start from installed guidance

- **Given** independent evidence of an active task
- **When** following the first installed example with a stable request shared across that task
- **Then** bind succeeds (0) on a distinct thread with minimal fields. Older confirmed-only notes and sharing stay conditional.

### [AC-09] Prepare a move or upgrade

- **Given** absolute checkout and common directory identities or conflicting third-party registrations
- **When** the Host moves a repository or upgrades devkit
- **Then** instructions cover verified handoff before and after moves without automatic reattachment and collision remedies for context in devkit.commands and context-reminder in both devkit.bundles and devkit.host.handlers.
