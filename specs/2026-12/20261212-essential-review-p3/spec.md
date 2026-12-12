---
id: SPEC-essential-review-p3
title: Include P3 findings in essential review and triage
summary: "Show optional, evidence-backed P3 findings in essential code review and explicit triage. Keep rework limited to P1 and distinguish review convergence from the caller’s remaining choices."
status: in-progress
created: 2026-12-12
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-essential-review-p3] Include P3 findings in essential review and triage

## 1. Problem Statement & Motivation

Handed off from proposal PROP-essential-review-p3 on 2026-12-12.
- **Preserved Materials**: `docs/materials/2026-12/20261212-essential-review-p3`
- Target Docs Blueprint: `PROP-essential-review-p3-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A reviewer can show that one reachable expression is hard to read without finding a defect or a maintenance cost.
The two-grade output of the essential reviewer has no place for that observation. Explicit triage also discards it.
Giving the caller a location, evidence and a small fix should let them weigh the suggestion without another fix round.
`MAT-essential-review-p3` records the baseline and alternatives.

## 2. User Stories

- **US-1** As a caller of `orchestrate`, I want to see evidence-backed suggestions after defect fixes so I can
  choose which to apply.
- **US-2** As a user of `review-triage`, I want the same optional suggestions checked independently of labels
  and source so I can distinguish outstanding choices from required fixes.

## 3. Non-Goals

**Scope Excluded** Changes to the shared stance, generic subagents, delivery workflows, code sweep, configuration,
dependencies and feature edges are outside this change. Triage gives no permission to edit files.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Require evidence even for an optional finding

- **Given** a correct conversion beside seconds inputs where only a reachable call reveals `timeout` is in
  milliseconds, a taste rename to `delay`, an unreachable guard and a formatter change
- **When** either skill grades them
- **Then** only the local rename to `timeout_ms` survives as optional P3 with `file:line`, evidence of ambiguity
  and a low-risk behavior-preserving fix. Without it all three counts are zero.

### [AC-02] Retain choices after rework

- **Given** one reachable defect, one maintainability improvement with a clear payoff and the AC-01 suggestion
- **When** the reviewer reports `P1=1 P2=1 P3=1` in that order and the defect is fixed
- **Then** only P1 goes to an implementer. Round two checks the fix and changed code without fresh P3.
  A clean `P1=0 P2=0 P3=0` ends review with each still-applicable P2 and optional P3 visible once, in order.

### [AC-03] Stop at the cap

- **Given** a prior defect still open or a reachable regression introduced by its fix
- **When** round two reports P1
- **Then** the caller gets the open P1 evidence for decision without a third round or a convergence claim.

### [AC-04] Triage all sources consistently

- **Given** duplicate optional findings and a reachable defect mislabeled P3
- **When** explicitly invoked on supplied findings or equivalent direct or delegated review
- **Then** triage reports 1/0/1 in severity order without edits. With only the suggestion it opens with
  `Summary: P1: 0, P2: 0, P3: 1 — Converged; no further review round needed` and shows one optional entry.

### [AC-05] Grade before filtering follow-up findings

- **Given** one resolved prior P3, one open prior P3, new P2 and P3 and a fix-introduced defect labeled P3
- **When** triage re-reviews the fixes
- **Then** the resolved item appears only under resolved with evidence. The open P3 and regression yield
  1/0/1 and `Fix P1 items, then re-review fixes only`. Without the regression, 0/0/1 converges.

### [AC-06] Verify the ambiguity independently

- **Given** incomplete cross-file claims about AC-01 and a taste-only rename
- **When** a direct or delegated verifier checks the cited use without proposed grades
- **Then** the verifier confirms the reachable ambiguity and refutes the unsupported one with location evidence
  and no grade. Triage keeps only the first as optional P3.
