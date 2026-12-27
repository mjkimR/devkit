---
id: SPEC-reconcile-settled-intent
title: Resolve documentation drift from settled intent
summary: Use the applicable decision to correct code or documentation within scope. Ask only when intent is unclear or would change, preserving independent approvals.
status: in-progress
created: 2026-12-27
related_capabilities: [CAP-DOCS-documentation-ownership, CAP-DLV-delivery-workflows, CAP-DLV-adaptive-development, CAP-DLV-maintenance-sweep]
related_usecases: [UC-run-a-maintenance-sweep]
workflow: sdd-spec-feature
---

# [SPEC-reconcile-settled-intent] Resolve documentation drift from settled intent

## 1. Problem Statement & Motivation

**Purpose.** Save people from repeating a decision when code and documents disagree.
The project owner settled this priority for future cases across devkit in this task.
The earlier requirement for human arbitration in `ADR-dual-source-of-truth-and-periodic-reconciliation`
§4 needs a partial replacement before implementation. Keep both sources of evidence and both sync intervals.

## 2. User Stories

- **US-1**: As a developer, I want an agent to correct the side that departed from my decision within its assignment.
- **US-2**: As the developer in `UC-run-a-maintenance-sweep`, I want to decide a finding's disposition without restating settled intent.

## 3. Non-Goals

1. **Scope Excluded**: Changing task or write authority, approvals, workflow stages, commands, sync cadence or sweep application.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Correct either side within authority

- **Given** the owner's lasting instruction in this task and a verified decision in force for the actor and entry
- **When** an SDD or Adaptive author finds stale documentation or code that violates the decision
- **Then** the author corrects the document in the first case and fixes the code in the second, with zero questions about settled intent.

Check the original clause even when it costs a lookup. Methods stay open within the assignment.
Follow `CAP-DOCS-documentation-ownership#protected-changes` and
`CAP-DLV-delivery-workflows#drift-repaired-without-a-question`. Keep out-of-scope repairs separate and all independent approvals intact.

### [AC-02] Refer only unresolved intent

- **Given** the same instruction and `CAP-DOCS-documentation-ownership#reasons-to-ask`
- **When** the evidence leaves unclear which side is wrong or a correction requires changing the person's intent
- **Then** the agent preserves the commitment and asks only about that unresolved effect, even if tests agree with the code.

Keep unrelated work moving. Follow `CAP-DOCS-documentation-ownership#missing-source` for a missing source.

### [AC-03] Keep the sweep read-only

- **Given** an explicitly invoked docs drift sweep under `ADR-essential-delegation-package` §4
- **When** an agent verifies a finding with or without the docs bundle
- **Then** the agent cites and recommends the correction a decision settles without asking again, or raises open intent in the one decision round.

The user retains disposition under `CAP-DLV-maintenance-sweep#one-decision-round`.
Unanswered findings stay pending, minor findings need no decision and the sweep applies zero changes.
The owner's instruction leaves the presentation open within these limits.
