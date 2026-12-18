---
id: SPEC-adaptive-parallel-exploration
title: Compare competing approaches in adaptive development
summary: Run independent trials against the same baseline, redirect effort as evidence arrives and verify the selected result before integration.
status: in-progress
created: 2026-12-18
related_capabilities: [CAP-DLV-adaptive-development]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-parallel-exploration] Compare competing approaches in adaptive development

## 1. Problem Statement & Motivation

The fastest build may have skipped a required test. Once the Host integrates it, a combined review
can find the defect but cannot compare discarded alternatives. Independent reproduction before
selection protects the choice in `UC-advance-an-idea`.

## 2. User Stories

- **US-1** As a developer delegating an outcome, I want early counterexamples to redirect effort
  while keeping enough capacity to verify the strongest result.
- **US-2** As a developer resuming interrupted trials, I want to recover the same alternatives
  without losing edits or accepting stale results.

## 3. Non-Goals

**Scope Excluded** includes a scheduler, leads, a fixed team, a trial ledger, changes to approach
selection or goal setting, and redesign of individual experiments.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Redirect a disqualified trial

- **Given** three disjoint hypotheses with common source, workload, environment, checks, ranking,
  tie rule, effort limits and verification reserve,
- **When** the first scheduling probe reveals a race,
- **Then** the Host stops that trial before its next probe, collects and preserves its result,
  and assigns a cold-cache challenge under a fresh brief and snapshot. Only bounded local choices
  stay with a writer. Only independent writers in separate worktrees run concurrently.

### [AC-02] Reject an incomplete build

- **Given** two passing task returns including one faster build missing a test,
- **When** a fresh non-author reviewer reproduces the baseline and both exact finalists,
- **Then** actual test lists, compatibility and a failure case expose the omission before integration.
  Only the qualifying result enters the full batch tier with independent combined review.
  A combined regression blocks landing under `CAP-DLV-adaptive-development#green-batch-landing`.

### [AC-03] Reject stale comparisons

- **Given** a changed base, workload or hybrid,
- **When** previous evidence is offered,
- **Then** the Host repeats affected checks on common inputs for the exact candidates.
  An unresolved tie keeps the eligible incumbent. Missing independent evidence or zero qualifiers
  leaves the last verified result intact with the gap reported.

### [AC-04] Recover serial trials

- **Given** overlapping scopes or unavailable isolation and an interruption after a dirty edit,
- **When** the Host resumes,
- **Then** current context, live owners, boundaries and actual edits determine the next action.
  No uncertain ownership is released. Each trial starts from the same verified state or waits.
  Every writing return gets the full task tier before release, including failures and losers.

### [AC-05] Recover an earlier same-path winner

- **Given** two eligible same-path candidates,
- **When** the first wins after its assignment was checked, preserved, dropped and cleared
  before the second snapshot and successful overlap check,
- **Then** a fresh bounded task reproduces its contents from the verified start.
  Passing the task tier, matching the artifact and refreshing independent evaluation precede integration.

### [AC-06] Use the ordinary path

- **Given** a known fix or insufficient capacity for independent verification,
- **When** choosing how to proceed,
- **Then** the Host starts zero competing trials and retains ordinary task and batch checks.
