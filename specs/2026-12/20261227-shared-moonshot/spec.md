---
id: SPEC-shared-moonshot
title: Shared moonshot exploration and explicit skill
summary: Give users a dedicated moonshot competition and let existing workflows reuse its ambitious, brief-only design method.
status: completed
created: 2026-12-27
related_capabilities: [CAP-DIST-essential-bundle, CAP-DIST-agent-projections, CAP-DLV-proposal-planning]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-shared-moonshot] Shared moonshot exploration and explicit skill

## 1. Problem Statement & Motivation

**Purpose.** Give users and workflow authors an ambitious alternative with time to test what makes it different.
A brief that only asks for ambition can leave the current architecture and realistic target unchallenged.

## 2. User Stories

- As a user I can explicitly request a bounded competition on the current problem or a supplied task.
- As a workflow author I can commission one ambitious design without starting that competition.

## 3. Non-Goals

- **Scope Excluded**: Changing host permissions, development gates, or existing activation triggers.
- **Scope Excluded**: A runtime scheduler, automatic publication or changes to distribution identity rules.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Independent design

- **Given** the user's request for more freedom and the isolation in `ADR-brief-only-moonshot-subagent` §4
- **When** a caller commissions a design
- **Then** it supplies a concrete extreme outcome, removes assumed limits, preserves real obligations and withholds conventional anchors.
  The designer returns a complete alternative, assumptions, reusable mechanisms and a falsification test without reading or changing the repository.

### [AC-02] Explicit competition

- **Given** the user request and global/intent/essential-skill-invocation §Priority
- **When** the optional skill is selected and explicitly invoked with or without a task
- **Then** it compares distinct conventional and ambitious attempts against a fixed check or rubric, reserves a probe within a stated budget,
  and stops on success, exhausted evidence or the cap. Only independently verified winners may be applied within authority.
  Missing roles are disclosed. The default selection projects no skill.

### [AC-03] Reusable guidance

- **Given** global/intent/bundle-placement §Priority and `CAP-DLV-proposal-planning#moonshot-brief`
- **When** an existing workflow calls the designer
- **Then** shared guidance applies without requiring the optional skill or changing the caller's scope, timing, records or fallback rules.
  A global skill works without project files.
