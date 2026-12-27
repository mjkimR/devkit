---
id: SPEC-moonshot-orchestration
title: Use shared orchestration in Moonshot
summary: Keep Moonshot independently invocable and reuse the delegation stance while protecting ambitious exploration and the resources to test it.
status: in-progress
created: 2026-12-27
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-moonshot-orchestration] Use shared orchestration in Moonshot

## 1. Problem Statement & Motivation

Moonshot runs its own competition. It needs the shared coordination rules without inheriting a general
comparison procedure that could reveal the baseline, reduce resources or skip an independent check.

## 2. User Stories

- **US-1** As a user I can invoke Moonshot alone and get the same delegation discipline as orchestration.
- **US-2** As a designer I can challenge inherited methods and have the riskiest assumption tested even when a conventional fix succeeds.

## 3. Non-Goals

1. **Scope Excluded** No extra invocation, installation change, new permissions or change to single-design callers.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Share the stance
- **Given** a standalone project or global installation
- **When** the user invokes Moonshot alone
- **Then** it reads the shared stance and design guidance locally, with working pattern links and no sibling skill dependency.

### [AC-02] Protect the competition
- **Given** a conflict with general delegation or comparison advice
- **When** running a competition
- **Then** preserve brief isolation, permission to replace unbound methods, independent scoring and a protected test per designer.
  Keep the four and six assignments per round and two and three round limits for normal and deep runs respectively.
  Queue work under concurrency limits, respecting actual resource limits and external authority.
