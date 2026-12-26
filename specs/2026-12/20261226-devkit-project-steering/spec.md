---
id: SPEC-devkit-project-steering
title: Set out devkit project goals for designers
summary: Give designers five brief project Steering topics while retaining the rules, reasons and exceptions at their existing sources.
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-documentation-ownership]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-devkit-project-steering] Set out devkit project goals for designers

## 1. Problem Statement & Motivation

**Purpose.** Help agents designing for devkit use the project owner's goals before they choose an approach.
Designers read every active project topic, but devkit has none. Copying contracts here would increase
every fresh designer's reading and leave maintainers with two places to keep in agreement.

## 2. User Stories

- **US-1** As a designer, I want to compare options against short project goals while preserving the
  decisions that govern my task.

## 3. Non-Goals

**Scope Excluded** includes changes to rules, delegation, reading order, budgets, tests, gates and bundle seeds.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Design with the five goals

- **Given** the project owner's instruction in this task and `ADR-project-steering-reading` §4,
- **When** a fresh SDD or Adaptive designer reads the project collection,
- **Then** exactly five short, direct Markdown files give distinct design guidance in plain English without IDs,
  frontmatter or declarations. They cover an AI coding agent's next action, human agency, checks at the
  boundary of a consequential mistake, sufficient context without redundant discovery, and maintainable complexity.

### [AC-02] Preserve authority and accepted costs

- **Given** `ADR-human-decision-authority` §4 and the existing delegation decisions,
- **When** a designer weighs a cheaper shortcut against required reading or delegated work,
- **Then** one shared passage identifies the project owner and project scope, leaves the goals unranked,
  preserves existing commitments and grants no further authority over exposure, risk or cost.
  People retain consequential choices. Agents retain discretion over reversible methods within their authority.
  No topic introduces a shortcut, a competing rule or a new approval.
