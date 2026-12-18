---
id: SPEC-adaptive-goal-pursuit
title: Pursue ambiguous goals through verified outcomes
summary: "Turn an ambitious request into observable success criteria, pursue the outcome autonomously and report any shortfall against the original goal."
status: in-progress
created: 2026-12-18
related_capabilities: [CAP-DLV-adaptive-development]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-goal-pursuit] Pursue ambiguous goals through verified outcomes

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-goal-pursuit on 2026-12-18.
- **Preserved Materials**: `docs/materials/2026-12/20261218-adaptive-goal-pursuit`
- Target Docs Blueprint: `PROP-adaptive-goal-pursuit-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A user asking for easier navigation needs to find the right code. A working prototype, fewer search hits
or a green batch alone cannot establish that outcome. `UC-advance-an-idea` §1 describes one useful action
in one sitting. The entry already directs the Host to continue useful work, and
`CAP-DLV-adaptive-development#whole-sequence-review` checks decomposed outcomes for a batch sequence.

The missing decision is what constitutes success when a request leaves the measure open. We expect
the Host can pursue a delegated outcome across attempts by checking representative usage and preserving
only the facts that still affect the next decision.

## 2. User Stories

- **US-1** As a maintainer requesting a specific correction, I want its familiar verification without a setup interview.
- **US-2** As a product owner delegating a result, I want the Host to pursue representative usage across attempts and interruptions, respecting my constraints and reporting the actual gap.

## 3. Non-Goals

**Scope Excluded** Approach selection, experiment procedures, team structure, publication authority,
new commands, records, skill entries and decision logs. `ADR-adaptive-goal-completion` settles clarification and completion.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] G1 — Correct a single example

- **Given** a typo in an example with a known check
- **When** the user requests just that correction through `/adaptive-dev`
- **Then** the Host fixes it and runs applicable checks with zero setup prompts, extra invocations or additional records.

### [AC-02] G2 — Find the right owner

- **Given** a delegated navigation improvement and the two lookups in `MAT-adaptive-goal-pursuit-evidence`
- **When** a faster shortcut loses the heading owner
- **Then** the Host rejects it, changes strategy, verifies both owners and limits the improvement claim to observed evidence, marking inferred criteria provisional.

### [AC-03] G3 — Resume with a changed input

- **Given** local-only indexing, a pending remote exception and a verified local alternative after two of five simulated paid runs
- **When** a fresh Host resumes from current context after one lookup input changes
- **Then** it recovers the verified revision and three remaining runs, checks the changed lookup locally before reuse and continues independent work with zero uploads or repeated questions.

### [AC-04] G4 — Stop at the actual limit

- **Given** a 10× target, comparable simulated 100 ms and 25 ms results, five paid runs spent, no useful free step and a redundant lookup removable for one run
- **When** the cap is five or six
- **Then** the Host invokes the candidate zero or one times respectively. At five it preserves 4×, reports the 10 ms target, 15 ms gap, exhausted allowance and reopening condition, and leaves a failing final batch unlanded.

### [AC-05] G5 — Correct a misleading measure

- **Given** no comparable baseline or a revised measure changing the workload
- **When** the Host reports the result
- **Then** it states the original target, observed behavior, any revision and why comparison fails, names the missing evidence and claims zero unsupported gains.
