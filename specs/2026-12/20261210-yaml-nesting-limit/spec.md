---
id: SPEC-yaml-nesting-limit
title: Frontmatter nesting past the YAML parser limit is invalid YAML
summary: Defines that frontmatter nested past the YAML library's nesting limit is reported as invalid YAML through FrontmatterError on every supported PyYAML release, and repairs the contract marker registration wording of two ADRs.
status: planned
created: 2026-12-10
related_capabilities: []
related_usecases: []
workflow: sdd-spec-bugfix
---
<!-- devkit:skeleton -->

# [SPEC-yaml-nesting-limit] Frontmatter nesting past the YAML parser limit is invalid YAML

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
