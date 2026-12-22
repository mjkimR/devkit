---
id: SPEC-orchestration-patterns
title: Select shared orchestration patterns on demand
summary: Route five standalone collaboration patterns from the essential stance and support direct selection by domain workflows.
status: completed
created: 2026-12-22
related_capabilities: [CAP-DIST-essential-bundle, CAP-DLV-deep-research]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-orchestration-patterns] Select shared orchestration patterns on demand

## 1. Problem Statement & Motivation

Domain coordinators need one collaboration method without importing unrelated instructions into their own or a worker's context.

## 2. User Stories

- **US-1**: As a coordinator, I want to choose by decision type or use a known pattern directly so that only relevant procedures load.
- **US-2**: As a domain skill author, I want to keep local roles, permissions and stop conditions when reusing a pattern.

## 3. Non-Goals

1. **Scope Excluded**: A runtime scheduler, new roles, mandatory review, model quotas and new configuration.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Selective routing
- **Given** the default essential preset or the standalone orchestrate skill
- **When** a coordinator needs a collaboration method
- **Then** five independent files resolve from the stance, each without a sibling prerequisite, and simple or sequential work needs zero pattern files.

### [AC-02] Targeted consumption
- **Given** a research, discovery, design, UI or spec review assignment
- **When** the workflow knows which pattern applies
- **Then** it can address that file directly, retain domain limits and give leaf workers only their own assignments.
