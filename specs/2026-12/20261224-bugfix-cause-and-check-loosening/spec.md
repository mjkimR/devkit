---
id: SPEC-bugfix-cause-and-check-loosening
title: Confirm bugfix causes and verify loosened checks
summary: Bugfix workflows confirm the cause before the fix, and reviewers verify and report changes that loosen a check.
status: completed
created: 2026-12-24
related_capabilities: [CAP-DLV-delivery-workflows, CAP-DLV-adaptive-development]
related_usecases: [UC-drive-development-to-integration]
workflow: sdd-spec-feature
---

# [SPEC-bugfix-cause-and-check-loosening] Confirm bugfix causes and verify loosened checks

## 1. Problem Statement & Motivation

The bugfix workflows require a reproduction before the fix and a passing result after it. Neither asks what produced
the failure, so a guard that hides the symptom satisfies both.

`spec-review` forbids weakening tests and acceptance criteria. It says nothing about other ways a change can make a
check pass, such as a raised limit, a new exclusion, a disabled rule or a suppression. The adaptive reviewer has the
same gap.

No incident in this repository is on record for either gap. The change closes them with guidance only.

## 2. User Stories

- **US-1**: As a maintainer, I want a bugfix to confirm its cause before the fix so that the defect is repaired where it
  starts.
- **US-2**: As a maintainer, I want a review to verify and name each loosened check so that I see it before
  integration.

## 3. Non-Goals

1. **Scope Excluded**: new workflow stages, envelope kinds, check names, gates, rules or CLI behavior.
2. **Scope Excluded**: a ban on loosening a check. A verified reason is enough.
3. **Scope Excluded**: a cause requirement for adaptive repairs, whose hypothesis and no-progress rules stay as they are.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Cause confirmed before the fix
- **Given** a reproduced defect under `sdd-spec-bugfix` or `sdd-session-bugfix`
- **When** the implementer reads the workflow's bugfix rules
- **Then** both workflows direct it to confirm the cause with runtime evidence before writing the fix, to repair what
  produces a state that should never exist, to revert changes a refuted hypothesis motivated, and to report the same
  fault found outside the task's scope

### [AC-02] Unconfirmed cause stays visible
- **Given** a defect whose cause runtime evidence cannot confirm
- **When** the implementer records the result
- **Then** the Green evidence, or the session report, states what remains uncertain and the work is not blocked

### [AC-03] The fix stage reaches the rule
- **Given** an implementer at stage `fix-verify`, which reads only that section of the bugfix reference
- **When** it starts the fix
- **Then** the section directs it to the workflow's cause rule first

### [AC-04] A loosened check is verified and named
- **Given** a diff that raises a limit, adds an exclusion, disables or downgrades a rule, or adds a suppression
- **When** `spec-review` or the adaptive `reviewer` role reviews it, a `low`-effort self-review included
- **Then** the reviewer verifies the reason and names the change in its return, and reports a loosening whose reason it
  cannot verify as a finding
