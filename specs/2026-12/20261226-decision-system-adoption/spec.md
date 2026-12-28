---
id: SPEC-decision-system-adoption
title: Apply the decision system to devkit's own documents
summary: 'Bring the remaining devkit documents and guidance in line with rule ownership and settled decisions: one owner for the feedback lookup, sweeps that read invariant documents and lookups before a question.'
status: completed
created: 2026-12-26
related_capabilities: [CAP-DLV-project-policy, CAP-DLV-delivery-workflows, CAP-DLV-backlog-and-milestones, CAP-DLV-maintenance-sweep, CAP-HARN-shared-code]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-decision-system-adoption] Apply the decision system to devkit's own documents

**Purpose.** The user decides something once and agents act on it everywhere in devkit. Documents and guidance written before
the human decisions milestone still state one rule twice, overlook rules that moved to an invariant document or ask the user without a
look at earlier decisions. A result that adds documents or questions misses the point.

## 1. Problem Statement & Motivation

An inventory of devkit's documents and bundles after `SPEC-invariant-documents` landed found these leftovers:

- `DOMAIN-feedback-lifecycle` and `CAP-DLV-delivery-workflows` repeat the recording lookup that `CAP-DLV-project-policy` owns.
  A domain document owns what a state means, not what is allowed (`CAP-DOCS-documentation-ownership#fact-type-routing`).
- The docs drift area of `code-sweep` reviews capability rules only (`FB-capability-only-rule-reviews-outside-docs`).
- The Backlog guidance grew past its tested size when `INV-request-ownership#session-reclassification` got its procedure.
- Two passages send a question to the user without the lookup that comes first: the move of shared code and the order of two
  proposals.

## 2. User Stories

- **US-1**: As the user, I want agents to use what I decided before they ask me about the order of proposals or a move of code.
- **US-2**: As an agent, I want one place that says what to record when I find existing feedback.

## 3. Non-Goals

1. **Scope Excluded**: Moving another subject into an invariant document. A subject moves when work is about it
   (`SPEC-invariant-documents`, "One subject moves at a time, completely").
2. **Scope Excluded**: New Intent records. The candidates found, such as who may consolidate feedback or change a milestone, are
   each answered by one rule, and `intent-writing` asks for no record then.
3. **Scope Excluded**: Repeating "act on a brief" in each role file. The constitution states it, and every role loads that first.
4. **Scope Excluded**: Other repositories.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] One owner of the recording lookup
- **Given** the documents on feedback
- **When** an agent looks for what a matched status allows
- **Then** `CAP-DLV-project-policy` states it, and `DOMAIN-feedback-lifecycle` and `CAP-DLV-delivery-workflows` cite it without a copy

### [AC-02] A sweep reads both rule kinds
- **Given** a project with invariant documents
- **When** `code-sweep` runs its docs drift area
- **Then** it reviews the rules of the selected capabilities and invariant documents

### [AC-03] Settled decisions before a question
- **Given** a decision of the user in force that covers the move of shared code or the order of two proposals
- **When** an agent reaches that step
- **Then** it applies the decision and names it, and it asks only without one

### [AC-04] The claimed draft keeps its procedure
- **Given** a draft that a `plan-<slug>` branch claims and that the user wants done as a session
- **When** an agent follows the Backlog guidance
- **Then** it finds the confirmation, the deletion and the discard of the branch in that order, and every file is within its size limit
