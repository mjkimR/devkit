---
id: SPEC-review-triage-loop
title: Move code review and fixes to review-triage
summary: Keep orchestration independent of code review. On explicit review-triage invocation fix P1 and P2, suggest P3 and repeat only for P1 within two rounds.
status: in-progress
created: 2026-12-22
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-review-triage-loop] Move code review and fixes to review-triage

## 1. Problem Statement & Motivation

Delegating implementation starts a code review before the caller has chosen to review.
Explicit triage stops at a report even for confirmed defects.

## 2. User Stories

- **US-1**: As a developer, I want to choose when review starts and get verified fixes for actionable findings.

## 3. Non-Goals

- **Scope Excluded**: Changing independent repository gates, the generic subagents or the severity thresholds.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Coordination alone
- **Given** a non-trivial change
- **When** the user invokes only `orchestrate`
- **Then** the coordinator MUST collect implementation and check results without starting review or rework.

### [AC-02] Fix without repeating
- **Given** supplied or freshly collected findings
- **When** explicit `review-triage` verifies P2 and P3 with no P1
- **Then** it MUST fix and check P2, suggest surviving P3 once and stop after this pass.

### [AC-03] Bounded follow-up
- **Given** a verified P1 with other grades
- **When** the first pass applies fixes
- **Then** triage MUST fix P1 and P2, recheck prior findings and fix-induced P1 regressions only,
  apply and verify eligible fixes in the second pass and stop with evidence of remaining issues.

### [AC-04] Limits and reporting
- **Given** a read-only request, an unavailable fix or a failed check
- **When** triage reports the outcome
- **Then** it MUST respect write limits and distinguish open findings from verified fixes and dropped claims.
