---
id: SPEC-layout-feedback-followups
title: layout-feedback-followups
status: planned
created: 2026-12-12
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-layout-feedback-followups] layout-feedback-followups

## 1. Problem Statement & Motivation

The 2026-12-11/12 batches (SPEC-feedback-followups, SPEC-workspace-layout-and-docs) left two open feedback records
whose fixes fell outside those units' write scopes. The user asked to clear open feedback and follow-ups after the
layout batch landed.

### Source feedback

Agreed scope (Host intent; the user asked for the feedback work and follow-ups to proceed):

- `FB-in-planning-error-docstring-omits-target-docs`: add `new --with-target-docs` on an existing bundle to the refused
  writes the `ProposalInPlanningError` docstring lists (`packages/devkit-spec/src/devkit_spec/base/errors.py`); docstring
  only, no behavior change.
- `FB-boundaries-cannot-name-new-top-level-roots`: let a proposal declare a not-yet-existing top-level directory it
  creates without a `RULE-proposal-boundaries` warning, or document the accepted convention (a new top-level path filled
  only by moves is covered by the owned source directory it moves from). Development picks the smaller correct option
  and keeps the rule's capability/reference docs and remediation text in step.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement layout-feedback-followups so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
