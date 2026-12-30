---
id: SPEC-knowledge-curation-generalization
title: Share evidence-based Knowledge curation across workflows
summary: Record verified internal or external explanations and corrections as they emerge within scope. Share search, evidence, placement and approval rules while preserving workflow-specific triggers and opt-in skill learning.
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DOCS-docs-bundle, CAP-HARN-agent-guidance, CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-knowledge-curation-generalization] Share evidence-based Knowledge curation across workflows

## 1. Problem Statement & Motivation

**Purpose.** Let agents keep verified explanations as they emerge. People should not have to request
each entry, decide when a task is complete or predict which findings someone will reuse.
Skillify spells out how to curate findings, but an investigation outside that skill can end with
only a raw run or a stale explanation.

## 2. User Stories

- **US-1**: As a developer, I want the conditions behind a diagnosis recorded while its evidence is available.
- **US-2**: As an agent, I want to find one verified explanation even when my workflow uses another topic.
- **US-3**: As a skill owner, I want to control learning and changes to the procedure.

## 3. Non-Goals

- **Scope Excluded**: A task completion sweep, a reuse score, new commands, formats, gates,
  dependencies, retrospective migration or expanded access to a source or destination.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Recognize a finding during work

- **Given** an investigation, comparison, experiment or diagnosis in ordinary work, SDD or Adaptive,
- **When** it verifies a new or changed explanation, condition, limit or supporting result that can stand alone,
- **Then** the agent assesses it then without waiting for task completion, another request or predicted reuse.

A lookup alone, a routine pass, a repeat, raw logs or an unverified inference yields zero Knowledge edits.
Keep raw evidence in Materials within authority regardless of future reuse.

### [AC-02] Compare the same evidence across workflows

- **Given** the same internal trial or external passage and two workflows with different default topics,
- **When** each checks a finding across permitted topics and namespaces,
- **Then** both use the one matching sense and verify each claim, revision, conditions and limits.

Separate observation, causal evidence and inference. Preserve project adoption with its owner.
For example, an observed offset in unrotated frames establishes no cause or result for rotated frames.

### [AC-03] Save additions within scope

- **Given** complete current evidence and authority for the finding and all citation repairs,
- **When** the agent verifies a new nonconflicting sense or simple supplement,
- **Then** it saves and reports the addition without another approval, preserving existing judgments and limits.

For a new sense use the caller's destination. Leave conflicts, changed judgments, adoption and procedure
changes unapplied pending authorized resolution. Check rules, references, alternate wording and exact
address resolution through to the supporting passage, including a glossary key.

### [AC-04] Return an unsaved candidate

- **Given** incomplete lookup, evidence, disclosure rights or write scope, including read-only assignments,
- **When** curation would require an unavailable passage or an unauthorized edit,
- **Then** return the proposed change, destination, permitted source details, limits and gap with zero partial edits.

Keep SDD Planning within the proposal, Development within assigned paths and Adaptive within the Host's
current iteration. Never move a duplicate into an accessible topic to bypass the boundary.

### [AC-05] Keep learning opt-in

- **Given** creator or generated skill use with learning unset, OFF or ON,
- **When** the skill checks findings or learns from actual work,
- **Then** lookup stays read-only and only explicit ON starts one review after work and checks.

With OFF, even a verified diagnosis produces zero automatic learning edits, reviews or proposals through
any route. Preserve requested maintenance. With ON, use the common criteria, reserve the shared
`skill-learning` topic for new experience and batch decisions on conflicts, judgments and procedure
changes. Keep mandatory checks independent. Missing docs leaves findings unsaved and independent work running.
