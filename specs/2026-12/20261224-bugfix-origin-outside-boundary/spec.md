---
id: SPEC-bugfix-origin-outside-boundary
title: Route a bugfix origin outside the boundary
summary: The bugfix fix stage says how to repair an origin outside the task boundary, and reviews count removed, skipped or weakened tests as loosened checks.
status: completed
created: 2026-12-24
related_capabilities: [CAP-DLV-delivery-workflows, CAP-DLV-adaptive-development]
related_usecases: [UC-drive-development-to-integration]
workflow: sdd-spec-feature
---

# [SPEC-bugfix-origin-outside-boundary] Route a bugfix origin outside the boundary

## 1. Problem Statement & Motivation

**Cause before fix** requires repairing what produces a state that should never exist. Stage `fix-verify` also says to
fix within the task's `_Boundary:`, which is written before the cause is confirmed. When the origin lies outside, the two
directives conflict and the stage names no way out, so a guard inside the boundary looks compliant.

The loosened-check rule lists limits, exclusions, rules and suppressions. It omits tests, so a reviewer can pass over a
removed or skipped test.

A wording review found both gaps; no incident is on record.

## 2. User Stories

- **US-1**: As an implementer, I want to know how to repair an origin outside my boundary so that I do not hide the
  symptom instead.
- **US-2**: As a maintainer, I want a review to name each removed, skipped or weakened test so that I see it before
  integration.

## 3. Non-Goals

1. **Scope Excluded**: new authority to write outside the boundary. The scope-extension limits stay as they are.
2. **Scope Excluded**: a wider search or repair of matching faults.
3. **Scope Excluded**: a change to `sdd-session-bugfix`, which has no `_Boundary:`.
4. **Scope Excluded**: permission to weaken a test to make a check pass.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] An origin outside the boundary has a route
- **Given** a spec bugfix whose failing state should never exist and whose confirmed origin lies outside
  the task's `_Boundary:`
- **When** the implementer reads stage `fix-verify`
- **Then** it directs them to a recorded scope extension for an adjacent file that is not denied when the
  characterized scope and contract stay unchanged, to a return to `characterize` when that scope changes, and to the Host otherwise, and never to a guard
  against the symptom

### [AC-02] A matching fault does not extend the boundary
- **Given** the same fault found elsewhere, outside the task's scope
- **When** the implementer reads the stage
- **Then** it directs them to report the match, not to extend the boundary for it

### [AC-03] A removed, skipped or weakened test counts as a loosened check
- **Given** a diff that removes, skips or weakens a test
- **When** `spec-review` or the adaptive `reviewer` role reviews it
- **Then** the loosened-check rule names that form, so the reviewer verifies its reason and names it
