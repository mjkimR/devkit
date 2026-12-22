---
id: SPEC-adaptive-single-trial
title: Compare one adaptive trial directly against the verified baseline
summary: Let the Host evaluate a single candidate without a separate reviewer. Keep independent reproduction for competing trials and independent review for the combined batch.
status: in-progress
created: 2026-12-22
related_capabilities: [CAP-DLV-adaptive-development]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-single-trial] Compare one adaptive trial directly against the verified baseline

## 1. Problem Statement & Motivation

The general trial procedure defers selection until independent comparison even when there is
only one change to compare with a verified baseline. This can duplicate work before batch review.

## 2. User Stories

As the owner in `UC-advance-an-idea`, I want the Host to evaluate one change directly and keep
independent checks when alternatives compete or a batch lands.

## 3. Non-Goals

**Scope Excluded** covers changing the workload, evidence requirements, delegation authority,
task checks, landing conditions or CLI. Record the review boundary in an ADR before implementation.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Single trial
- **Given** a single cache change against the verified version
- **When** the Host selects a result in ordinary work or convergence
- **Then** the Host compares both on the same workload and conditions without a separate trial reviewer.

### [AC-02] Inconclusive evidence
- **Given** a candidate that skips required work or a gain within measurement noise
- **When** the Host checks the comparison
- **Then** it claims no gain, keeps the eligible incumbent and reports any verification gap.

### [AC-03] Competing trials
- **Given** two alternatives for the same decision, even if run serially
- **When** only one finalist remains or convergence begins
- **Then** selection still requires independent reproduction of the baseline and each finalist.
  If none qualifies, retain the last verified result and report the gap.

### [AC-04] Shared checks
- **Given** either selection path
- **When** the Host retains a result for the batch
- **Then** representative usage, applicable task and project checks and independent combined review still apply.
