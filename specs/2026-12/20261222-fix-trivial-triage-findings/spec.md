---
id: SPEC-fix-trivial-triage-findings
title: Fix trivial findings during review triage
summary: review-triage fixes a trivial P3 finding in the same pass when the edit is small and changes no behavior, contract, documented rule or test expectation.
status: in-progress
created: 2026-12-22
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-fix-trivial-triage-findings] Fix trivial findings during review triage

## 1. Problem Statement & Motivation

`review-triage` leaves every P3 finding to the user, to keep optional work from growing a review. A P3 finding whose fix
is a few harmless lines then costs the user a second request that is larger than the fix.

## 2. User Stories

- **US-1** As a developer I get trivial P3 findings fixed together with the P1 and P2 findings and decide only on the rest.

## 3. Non-Goals

**Scope Excluded** The evidence threshold of each grade, the round limit, the report-only mode and the P3 rules of `code-sweep`.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Fix a trivial suggestion
- **Given** a confirmed P3 finding whose fix takes a few lines inside the target and alters no behavior, public name, contract, documented rule or test expectation
- **When** `review-triage` applies fixes, also when P3 is the only grade present
- **Then** it fixes the finding after the P1 and P2 findings and reports it as an applied change.

### [AC-02] Leave the rest to the user
- **Given** a P3 finding that misses one of these conditions, or whose fix makes a check fail or cannot be verified
- **When** the pass ends
- **Then** the code holds no edit for it and the report lists it once as a suggestion.

### [AC-03] Start no extra round
- **Given** a pass whose only edits fix P3 findings
- **When** its checks finish
- **Then** the review stops.
