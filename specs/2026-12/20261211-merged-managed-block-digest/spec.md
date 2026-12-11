---
id: SPEC-merged-managed-block-digest
title: Accept a merged managed guidance block that matches a devkit rendering
summary: Sync, remove and status treat a recorded guidance block whose digest differs but whose content equals this run's or the plain sync rendering as devkit-owned, not a user edit.
status: planned
created: 2026-12-11
related_capabilities: []
related_usecases: []
workflow: sdd-spec-bugfix
---
<!-- devkit:skeleton -->

# [SPEC-merged-managed-block-digest] Accept a merged managed guidance block that matches a devkit rendering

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
