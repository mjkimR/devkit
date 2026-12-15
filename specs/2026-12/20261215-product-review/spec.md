---
id: SPEC-product-review
title: Product review skill for essential
summary: "Ship an explicitly invoked product review skill that compares alternatives against user tasks and evidence, independently or with orchestrate and moonshot."
status: completed
created: 2026-12-15
related_capabilities:
  - CAP-DIST-essential-bundle
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-product-review] Product review skill for essential

## 1. Problem Statement & Motivation

A product owner needs to decide what to keep, change, combine or stop. An isolated review of each idea can
miss conflicts between improvements or shift recovery work onto users. The method should travel with the
skill and work even when a host offers no subagents.

## 2. User Stories

- **US-1** As a product owner, I want to compare options against the same task and exception before investing.
- **US-2** As a reviewer, I want independent alternatives tested against observations from the current product.

## 3. Non-Goals

1. **Scope Excluded** — Implementing recommendations, changing generic agent contracts, adding a CLI or
   changing which preset installs by default.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Explicit installation

- **Given** a consumer with the default essential preset
- **When** the consumer selects `essential:skills`
- **Then** the projection gains `product-review` with its local resources, user invocation, no context prerequisite
  and global eligibility. The default preset alone supplies no skill.

### [AC-02] Standalone review

- **Given** a host without a project installation or delegation authority
- **When** the user explicitly invokes `product-review`
- **Then** the skill routes discover, rethink, expand, validate, simplify and full through the relevant subset
  of seven phases. It grants no delegation or implementation authority.

### [AC-03] Coordinated alternatives

- **Given** explicit orchestration and a request for alternatives or a major design fork
- **When** the coordinator assigns current-state investigation and independent design
- **Then** scouts collect evidence and moonshot receives only the goal, outcomes and constraints. The coordinator
  tests assumptions against evidence and reports missing roles without substituting another agent type.

### [AC-04] Comparable decisions

- **Given** a full review with a normal task and a consequential exception
- **When** the reviewer evaluates compatible proposals together and simplifies the result
- **Then** the reviewer compares the baseline, combined design and minimum option through recovery, separates
  observations from assumptions and reports a recommendation, the strongest counterevidence and a test that
  could reverse it.
