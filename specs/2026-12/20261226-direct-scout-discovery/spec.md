---
id: SPEC-direct-scout-discovery
title: Delegate SDD decision discovery directly to Scouts
summary: Give Scouts bounded access to find governing decisions and exceptions before substantive briefs, and let callers verify decisive sources without repeating the entire search.
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-DLV-delivery-roles, CAP-HARN-agent-guidance]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-direct-scout-discovery] Delegate SDD decision discovery directly to Scouts

## 1. Problem Statement & Motivation

**Purpose.** Let SDD callers find governing decisions and exceptions through the existing Scout without
having to finish the search themselves before sending it out.

The brief needs the result of its own lookup. A specialist between the caller and Scout adds a handoff
and leaves this dependency in place. Word matches vary by language. Loading entire catalogues costs context before relevance is known.

## 2. User Stories

- **US-1** As the activity owner, I want to assign an open evidence question and keep the decision.
- **US-2** As a Scout, I want a route from the affected entry to exceptions even when ranking misses them.

## 3. Non-Goals

**Scope Excluded** New roles, search infrastructure, permissions, agent trials, savings estimates and
changes to approval, review, model selection or general nesting limits.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Assign an open question directly

- **Given** the user's direct Scout decision in this task, replacing the coordinator option of
  `ADR-sdd-delegation-depth` §4 and only the pre-brief obligation of `ADR-decision-context` §4 for this lookup
- **When** the Host or current activity worker needs SDD document evidence and delegation is permitted
- **Then** it can search itself where allowed or send one or more independent questions directly to Scouts,
  with no intermediary. An early brief gives purpose, known constraints and sources if any, unresolved
  actor, entry and effect, starting points, allowed read roots and revision. It needs no discovery result.
  This accepts caller verification and leaves the split open. A partial superseding ADR is required before implementation.

### [AC-02] Recover a missed exception

- **Given** the user’s progressive disclosure decision in this task, replacing the word search clause of
  `ADR-decision-discovery` §4, and an unfamiliar language, generated alias or undeclared subject
- **When** a Scout follows a source through owners, choices, Intent, citations and replacements
- **Then** the Scout reports applicable originals with IDs, clauses, locations and exceptions, including
  surviving clauses after partial supersession. Check relevant pages and history even at extra reading cost.
  Start with entry and owner metadata, open relevant rules and then decisive originals. No keyword or
  embedding search at any step, including retries. Stop a verified positive lookup once effects and
  exceptions are covered. Reserve full paginated metadata traversal for unresolved gaps, unlinked or
  area-free choices and verifying absence. Incomplete coverage stays visible. A verified empty result names its scope.

### [AC-03] Keep authority with the caller

- **Given** `ADR-decision-context` §4 and `ADR-decision-discovery` §4
- **When** the caller folds early evidence
- **Then** it checks returns, decisive originals, exceptions and combined coverage before choosing or briefing
  substantive work. It may reuse unchanged verified discovery. Conflicting, missing, stale or inaccessible
  evidence holds the affected choice while independent work proceeds. Scouts make no decision, write no
  artifact and never delegate on this path.

### [AC-04] Keep the other routes

- **Given** `ADR-sdd-delegation-depth` §4, `ADR-decision-context` §4, `CAP-DLV-proposal-planning#moonshot-brief`
  and `CAP-DLV-delivery-workflows` §3
- **When** ordinary research, implementation or review is assigned
- **Then** keep full substantive briefs, restricted moonshot inputs, separately requested Scout materials,
  no fixed SDD depth, host and role limits, effort, checks and approvals. Adaptive retains discretion
  despite less uniform runs. Explicit `/orchestrate` keeps active handoff despite extra time and tokens.
