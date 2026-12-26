---
id: SPEC-sdd-delegation-depth
title: Remove the fixed SDD delegation depth limit
summary: "Let authorized SDD roles delegate without a fixed project depth cap while preserving role authority, accountability and verification."
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-DLV-delivery-roles, CAP-HARN-agent-guidance]
related_usecases: [UC-plan-and-hand-off-a-proposal, UC-drive-development-to-integration]
workflow: sdd-spec-feature
---

# [SPEC-sdd-delegation-depth] Remove the fixed SDD delegation depth limit

## 1. Problem Statement & Motivation

**Purpose.** Let SDD planners and developers judge whether a specialist can improve document discovery by
coordinating scouts. The fixed ceiling currently rules out that arrangement before they can assess its value.
The user chose to remove the depth condition for SDD. A lasting revision of two decisions requires an ADR
before implementation.

## 2. User Stories

- **US-1** As an activity owner, I can compare direct discovery with authorized coordination on the merits
  in both `UC-plan-and-hand-off-a-proposal` and `UC-drive-development-to-integration`.
- **US-2** As the Host, I can still identify who owns the result and check that each role stayed within its authority.

## 3. Non-Goals

**Scope Excluded** Adding a role, requiring a lead or an experiment, granting delegation to leaves, changing
platform limits, or revising Adaptive development, explicit `/orchestrate`, review effort or approval policy.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Authorized discovery

- **Given** a platform that permits nesting and an assignment and role contract that permit a read-only specialist
  to coordinate scouts during SDD Planning or Development
- **When** the activity owner weighs direct document discovery against that arrangement
- **Then** the guidance allows both, with zero fixed SDD depth limits and no mandatory extra handoff.

Read the user's depth decision for this task and the depth clauses in `ADR-spec-worktree-orchestrator` §4
and `ADR-orchestration-stance-as-docs-skill` §4. A specialist can cost another handoff. Its usefulness stays open.

### [AC-02] Authority at every handoff

- **Given** an implementer, a review lens, or a proposed handoff outside an assignment, role or platform limit
- **When** the caller applies the revised guidance
- **Then** an implementer still performs its own assignment without Git writes, lenses stay siblings under one
  snapshot pair, and an unauthorized handoff remains unavailable. One activity owner verifies the combined result,
  records evidence and waits for all nested work. The Host retains lifecycle decisions.

Read the remaining §4 clauses of both decisions in AC-01 and `CAP-DLV-delivery-roles#read-only-lens-batch`.
The existing checks cost time and preserve accountability in either arrangement.

### [AC-03] Entry boundaries

- **Given** no user request for leads
- **When** an SDD caller applies the shared stance after the change
- **Then** the change grants zero new lead assignments and changes zero explicit `/orchestrate` or Adaptive rules.

Read `ADR-leads-on-request`, `ADR-active-orchestrate-delegation`, `ADR-orchestrate-fewer-limits` and
`ADR-adaptive-host-discretion` §4. The user controls the added cost of a lead. Adaptive method choice and
explicit orchestration's active delegation remain independent.
