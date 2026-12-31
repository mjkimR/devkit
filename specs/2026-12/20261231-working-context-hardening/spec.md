---
id: SPEC-working-context-hardening
title: Recover one current direction with lightweight working notes
summary: "Keep one effective direction through corrections, bounded discovery, evidence lookup, updates and worktree retirement."
status: in-progress
created: 2026-12-31
related_capabilities: [CAP-DIST-working-context, CAP-HARN-agent-guidance]
related_usecases: [UC-route-development-intent]
workflow: sdd-spec-feature
---

# [SPEC-working-context-hardening] Recover one current direction with lightweight working notes

## 1. Problem Statement & Motivation

**Purpose.** After losing every ID a returning agent needs the current next check and a way to verify it.
Old instructions can survive reassignment, an unlocked first lookup can miss a sharing hold, and an
integration can remove the only checkout where a note can be closed. Large progress reports displace decisions.

## 2. User Stories

- **US-1**: As a delegate I want my corrected check before my first action and only my own progress.
- **US-2**: As Host I want to compare late work with the current direction and preserve valid results across checkout removal.
- **US-3**: As a returning agent I want a compact reminder even without an ID and an explicit safe update path.

All three follow `UC-route-development-intent` steps 2r and continuation after change or context loss.

## 3. Non-Goals

1. **Scope Excluded**: Runtime automation, history management, new authority, automatic note deletion,
   hidden mutation targets, changes to hooks, task selection, Git lifecycle commands or approval policy.

## 4. Acceptance Criteria & Behavioral Contracts

For all scenarios apply the user's hardening request, global/intent/orchestration-purpose §Priority and
global/intent/agent-runtime-ownership §Priority. Keep decisions ahead of speed, allow explicit recovery,
and leave execution with the host. Notes remain optional. Retain `CAP-DIST-working-context` rules 1–32,
refining presentation, correction and retirement within those guarantees.

### [AC-01] Replacement and correction

- **Given** a writer told to edit a README and another assignment B
- **When** the Host replaces the caller with unchanged role and scope but a review-only brief, or corrects a live assignment
- **Then** every successful view including confirmed, tag, detail and evidence exposes one effective direction,
  no superseded action or pending instruction, private progress only on request and B unchanged.
  Keep rules 26–32 including refusal of incompatible replacements. A masked writer action fails explicitly
  with exit 2. A stale result cannot overwrite the changed version.

### [AC-02] Resolve decisions

- **Given** a Host note saying to stage changes with an obsolete completion and pending question
- **When** the Host checkpoints a do-not-stage instruction with its reason and next check
- **Then** all views show only the revised direction, dropping obsolete completion and pending text.
  Explicit resolution clears pending or outstanding without clearing another field. Keep rules 8–10.

### [AC-03] Coherent membership

- **Given** an absent store, a reported shared identity or an unrelated malformed note
- **When** native or confirmed discovery races initial binding, sharing and correction
- **Then** a missing directory never becomes an unlocked read. Lookup creates nothing and holds block both views.
  Unsafe discovery fails closed with exit 2 and no private content. Provide bounded diagnosis and preservation
  under rules 6, 7, 15 and 24.

### [AC-04] Explicit update

- **Given** independent active task and assignment proof
- **When** a permitted caller checkpoints without supplying project, worktree or caller
- **Then** Git and the native ID supply those three values. Reject conflicts, missing active proof, name-only
  selection, wrong role, scope and stale writes with exit 2. Keep rules 1–3, 8, 17, 21 and 22.

### [AC-05] Bounded return

- **Given** a distinct thread with one or many readable assignments
- **When** it refreshes without IDs, by name, by tag or with confirmation
- **Then** default output omits progress and evidence, marks truncation, shows current decisions, next checks,
  corrections and a request locator, and signals further pages. Limit each page to five results.
  Explicit detail and evidence recover full fields for a single authorized match under rules 4–7 and 18–21.

### [AC-06] Independent evidence and handoff

- **Given** a long task, first delegation, interruption, late report or fresh checkout without notes
- **When** a Host or delegate resumes SDD or Adaptive work
- **Then** installed guidance offers optional binding and a runnable update, points from request to independent
  evidence, holds dependent actions on lost proof and rechecks results before reuse under
  `CAP-HARN-agent-guidance` rules 50–57. A fresh clone recovers only the authorized durable handoff.

### [AC-07] Close before removal

- **Given** an optional note in an SDD Planning or Development checkout
- **When** preparing removal including automatic integration
- **Then** guidance places selective salvage, destination check and conditional retirement before cleanup
  while evidence is active. Reuse of a retired checkout path returns no note. For an already removed
  checkout give a bounded authorized recovery preserving records and holds under rules 11–17 and 23–25.

## 5. Security and Privacy

Keep identities distinct, local paths private and notes free of sensitive material. A reminder proves no authority.
No fallback may widen scope or bypass a hold.
