---
id: SPEC-shorten-spec-rule-packaging
title: Shorten the governance rule packaging reference
summary: Keep the governance capability within its file budget while retaining the rule deployment and test contracts.
status: in-progress
created: 2026-12-23
related_capabilities: [CAP-GOV-spec-rules]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-shorten-spec-rule-packaging] Shorten the governance rule packaging reference

## 1. Problem Statement & Motivation

At `168287c4c`, `CAP-GOV-spec-rules` measures 65,703 bytes against a 65,536-byte budget.

## 2. User Stories

- **US-1** As a rule author I need concise packaging and test instructions that pass hygiene checks.

## 3. Non-Goals

- **Scope Excluded** Changes to validation, rule ownership, paths or file budgets.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Packaging reference fits the budget

- **Given** the existing packaging instructions in section 4.3
- **When** a maintainer runs the hygiene check
- **Then** the file fits the byte budget and retains the rule IDs, locations, loading and test instructions.
