---
id: SPEC-orchestrate-fewer-limits
title: Recommendations instead of fixed limits in orchestrate
summary: Orchestrate replaces its repair, lookup, substitution, comparison and nesting limits with recommendations and keeps the limits that prevent a certain loss.
status: in_progress
created: 2026-12-25
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-orchestrate-fewer-limits] Recommendations instead of fixed limits in orchestrate

## 1. Problem Statement & Motivation

`orchestrate` stops a part after one failed repair, allows three lookups, refuses to replace a missing subagent, compares
the worktree around every batch of readers and fixes the nesting depth. The user wants the standard of
`ADR-adaptive-host-discretion` here too: recommend, and fix a limit only where breaking it surely loses work.

## 2. User Stories

- **US-1**: As a user of `orchestrate`, I want the coordinator to keep going while it makes progress so that solvable
  work does not stop at a number.

## 3. Non-Goals

1. **Scope Excluded**: SDD. Its skills and workers keep every limit of their own.
2. **Scope Excluded**: What the user chose for `orchestrate`: active delegation, review and leads only on request, no modes.
3. **Scope Excluded**: Other skills that stop when a generic subagent is missing, such as `polish-skill`.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Repairs follow evidence
- **Given** a required check that fails, for the coordinator or a lead
- **When** a repair is handed off
- **Then** repairs continue while they bring new evidence
- **And** when they repeat the same failure, the approach changes or the open failure is reported

### [AC-02] No lookup count
- **Given** a new task
- **When** the coordinator splits it
- **Then** it makes the quick lookups the split needs, before deeper reading, with no fixed number

### [AC-03] Missing subagents are replaced
- **Given** a host without a generic subagent the skill routes to
- **When** the coordinator needs it
- **Then** another available subagent gets the work under the same boundaries, and the user learns what changed and what
  isolation or independence is missing

### [AC-04] Comparison where it helps
- **Given** concurrent writers or readers
- **When** a batch ends
- **Then** the writers' actual changes are checked against their scopes, with a before-and-after comparison as the default
- **And** readers are compared only when something suggests that one wrote

### [AC-05] Depth is a recommendation
- **Given** a lead
- **When** the coordinator briefs it
- **Then** three tiers are the default, deeper nesting needs a clear benefit and a tighter workflow limit still wins

### [AC-06] SDD unchanged
- **Given** the SDD skills and workers
- **When** this change lands
- **Then** their text and limits are unchanged
