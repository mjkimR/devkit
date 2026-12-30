---
id: SPEC-knowledge-curation-generalization
title: Share evidence-based Knowledge curation across workflows
summary: Curate Knowledge only on user request or in a workflow that explicitly enables automatic curation. Provide an explicit kit-knowledge entry for conversation experience and designated Materials.
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DOCS-docs-bundle, CAP-HARN-agent-guidance, CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-knowledge-curation-generalization] Share evidence-based Knowledge curation across workflows

## 1. Problem Statement & Motivation

**Purpose.** Give agents one way to curate verified explanations while people retain control
of when curation starts. A useful diagnosis can guide a fix without creating a Knowledge entry.
A workflow that explicitly enables learning can save qualifying findings at its own review point.

## 2. User Stories

- **US-1**: As a developer, I want to request a diagnosis without also requesting Knowledge edits.
- **US-2**: As an agent, I want to find one verified explanation even when my workflow uses another topic.
- **US-3**: As a skill owner, I want to control learning and changes to the procedure.
- **US-4**: As a developer, I want to request curation from this conversation or Materials I designate.

## 3. Non-Goals

- **Scope Excluded**: A task completion sweep, a reuse score, new commands, formats, gates,
  dependencies, retrospective migration or expanded access to a source or destination.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Require a request outside explicitly enabled workflows

- **Given** ordinary work, SDD or Adaptive, including an investigation, comparison, experiment or diagnosis,
- **When** the agent verifies a new finding, supplement or correction with write access but no curation request,
- **Then** lookup and reuse stay read-only with zero Knowledge edits or unsolicited curation candidates.

Start curation only on explicit user request or at a workflow step explicitly authorized to curate
automatically. Check the same finding with both triggers. A lookup alone, routine pass, repeat, raw logs
or unverified inference yields zero Knowledge edits. Keep raw evidence in Materials within authority
regardless of future reuse.

### [AC-02] Compare the same evidence across workflows

- **Given** the same internal trial or external passage and two workflows with different default topics,
- **When** each checks a finding across permitted topics and namespaces,
- **Then** both use the one matching sense and verify each claim, revision, conditions and limits.

Separate observation, causal evidence and inference. Preserve project adoption with its owner.
For example, an observed offset in unrotated frames establishes no cause or result for rotated frames.

### [AC-03] Save additions within scope

- **Given** requested or explicitly enabled curation, complete current evidence and authority for the finding and all citation repairs,
- **When** the agent verifies a new nonconflicting sense or simple supplement,
- **Then** it saves and reports the addition without another approval, preserving existing judgments and limits.

For a new sense use the caller's destination. Leave conflicts, changed judgments, adoption and procedure
changes unapplied pending authorized resolution. Check rules, references, alternate wording and exact
address resolution through to the supporting passage, including a glossary key.

### [AC-04] Return an unsaved candidate

- **Given** incomplete lookup, evidence, disclosure rights or write scope, including read-only assignments,
- **When** requested or explicitly enabled curation would require an unavailable passage or an unauthorized edit,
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

### [AC-06] Invoke Knowledge curation directly

- **Given** the opt-in Essential skills preset in project or user-global scope,
- **When** the user invokes `/kit-knowledge` or `$kit-knowledge` for current experience or designated Materials,
- **Then** the skill applies the same checks to new or existing Knowledge within existing permissions.

Installation alone starts zero work. Default subagent selection exposes no skill. A conversation
can identify evidence but cannot serve as a cited passage. Without docs support or a citable result,
report the gap and make zero Knowledge edits. Preserve independent work and disclose no private details.
