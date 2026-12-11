---
id: SPEC-staged-rules-ignored-receipt
title: Staged rules gate keeps an ignored installation receipt
summary: The staged rules evaluation resolves installed bundles and rules from the working-tree receipt when .devkit/installation.json is not tracked, so config entries for selected bundles' rules no longer fail as unknown.
status: planned
created: 2026-12-11
related_capabilities: []
related_usecases: []
workflow: sdd-spec-bugfix
---
<!-- devkit:skeleton -->

# [SPEC-staged-rules-ignored-receipt] Staged rules gate keeps an ignored installation receipt

## 1. Problem Statement & Motivation

<Describe the problem, who has it and why it matters now.>

## 2. Defect Characterization

- **Current behavior**: <trigger, environment and the observed wrong result, with evidence>
- **Expected behavior and its basis**: <the result the existing contract requires, citing its capability, use case, ADR or test>
- **Behavior to preserve**: <call paths, input boundaries and contracts that must keep working, with their tests>
- **Reproduction conditions**: <the command, data and environment that reproduce the defect>

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
