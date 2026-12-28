---
id: SPEC-shared-reference-first
title: Share reference-first guidance across development
summary: Consult applicable references before optional experiments in SDD and Adaptive. Distinguish experiments from tests and retain Adaptive iteration and stopping guidance.
status: in-progress
created: 2026-12-28
related_capabilities: [CAP-HARN-agent-guidance, CAP-DLV-adaptive-development]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-shared-reference-first] Share reference-first guidance across development

## 1. Problem Statement & Motivation

**Purpose.** Help agents in both approaches avoid experiments that merely rediscover established answers.
A reference can settle a method while leaving the project's behavior unverified.

## 2. User Stories

- **US-1** As a developer, I want SDD and Adaptive agents to reuse applicable evidence when choosing a method.
- **US-2** As a maintainer, I want tests to keep checking expected behavior even when a reference settles the method.

## 3. Non-Goals

- **Scope Excluded** Adding a search gate, changing test requirements or moving Adaptive trial management into SDD.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Choose a method in either approach

- **Given** a Host or delegate using SDD or Adaptive
- **When** choosing a method before or during implementation
- **Then** the shared guidance allows direct work for a clear choice and local evidence for local-only questions.
  For other uncertain choices it prefers applicable external references before optional experiments.
  It keeps private details local and stops the search once the choice is settled.

### [AC-02] Resolve an outstanding question

- **Given** weak, conflicting, missing or inaccessible sources or a question only local conditions can settle
- **When** existing observations leave a choice open
- **Then** select the least costly authorized experiment only if the result could change the next action.

### [AC-03] Preserve verification

- **Given** a reference that settles the method
- **When** deciding which work remains
- **Then** distinguish experiments that resolve uncertainty from tests that verify expected behavior.
  Preserve requested experiments, tests and required verification independently of reference availability.

### [AC-04] Revisit a method in Adaptive

- **Given** an assumption fails or a result falls short
- **When** Adaptive revisits the method
- **Then** it uses the shared guidance and retains its own pruning, comparison, stopping and retained-result checks.
