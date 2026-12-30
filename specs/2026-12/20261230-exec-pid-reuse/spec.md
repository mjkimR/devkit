---
id: SPEC-exec-pid-reuse
title: Keep tracking orphans when process IDs are recycled
summary: Prevent completed child groups and historical process IDs from interrupting long isolated runs. Continue tracking orphaned children and refuse unsafe signalling, terminal results and cleanup when ownership is uncertain.
status: planned
created: 2026-12-30
related_capabilities: []
related_usecases: []
workflow: sdd-spec-bugfix
---
<!-- devkit:skeleton -->

# [SPEC-exec-pid-reuse] Keep tracking orphans when process IDs are recycled

## 1. Problem Statement & Motivation

<Describe the problem, who has it and why it matters now.>

## 2. Defect Characterization

- **Current behavior**: <trigger, environment and the observed wrong result, with evidence>
- **Expected behavior and its basis**: <the result the existing contract requires, citing its capability, invariant document, use case, ADR or test>
- **Behavior to preserve**: <call paths, input boundaries and contracts that must keep working, with their tests>
- **Reproduction conditions**: <the command, data and environment that reproduce the defect>

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
