---
id: SPEC-polish-purpose-check
title: Check a polished skill against its purpose
summary: The polish skill reports when an agent can follow a skill without giving the user its intended result, or keeps work the skill assigns to a subagent.
status: in-progress
created: 2026-12-24
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-polish-purpose-check] Check a polished skill against its purpose

## 1. Problem Statement & Motivation

`polish-skill` compares a skill with its earlier version. A skill that misses its purpose in both versions passes. The
`orchestrate` skill told the coordinator to delegate without saying when, and later gained an exception for inline work.
Its delegation checks ask for waste in delegating, not for assigned work the main agent keeps.

## 2. User Stories

- **US-1**: As a skill author, I want a polish run to tell me when an agent can follow my skill and still miss its
  purpose, so that I can redesign it.
- **US-2**: As a skill author, I want to learn when the main agent keeps work the skill assigns to a subagent.

## 3. Non-Goals

1. **Scope Excluded**: Applying a redesign during a polish run.
2. **Scope Excluded**: More critique rounds, comparison runs or subagents than a run has today.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Purpose check
- **Given** a target skill, changed or not
- **When** the critic traces an ordinary request
- **Then** it states the result a user should observe, taken from the description and the stated purpose, and returns a
  behavior proposal when an agent can follow every line and miss that result

An exception to the purpose is reported when it covers many ordinary requests or is left to the agent's judgment. An
explicit, bounded exception that still gives the user the result, or a deliberately stated limit, is accepted.

### [AC-02] Kept work
- **Given** a skill that assigns work to a subagent
- **When** no line says when to hand that work off, so the main agent does it
- **Then** the critic names the missing trigger in a behavior proposal

### [AC-03] Report without a change
- **Given** either finding
- **When** the run reports
- **Then** the report states whether the purpose is met or at risk with the reason, also for a clean outcome, and the
  proposal stays unapplied

The purpose is at risk while a purpose proposal of either critique round stays open. A run that ends before a critique
reports that the purpose was not checked.
