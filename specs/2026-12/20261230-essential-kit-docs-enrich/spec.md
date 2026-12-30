---
id: SPEC-essential-kit-docs-enrich
title: Add kit-docs-enrich to the optional essential skills
summary: Help maintainers recover missing decisions, verified findings and practical guidance without duplicating existing documentation. Validate discovery, selective application and repeat lookups in projects with and without devkit.
status: in-progress
created: 2026-12-30
related_capabilities: [CAP-DIST-essential-bundle]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-essential-kit-docs-enrich] Add kit-docs-enrich to the optional essential skills

## 1. Problem Statement & Motivation

**Purpose.** Help maintainers of established projects answer recurring questions from evidence. A missed
decision can trigger another debate. Repeating it in a second place can leave two conflicting answers.

## 2. User Stories

- **US-1** As a maintainer I want to see where the next reader would fail and the smallest useful correction.
- **US-2** As a contributor I want to apply only agreed changes and check the next reader can find the answer.

## 3. Non-Goals

1. **Scope Excluded** — Automatic writes on invocation, installation, exhaustive coverage, new document
   requirements, changes to other skills, runtime changes and remediation of pilot repositories.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Selection and explicit invocation
- **Given** a project or global installation, including a project without devkit or subagents
- **When** a maintainer selects essential skills
- **Then** `kit-docs-enrich` ships with its own references, starts only on explicit invocation and adds zero default skills.

The user chose essential placement. Preserve low idle context cost per global/intent/essential-skill-invocation
and personal asset selection per global/intent/bundle-placement, both Priority. Wording stays open.

### [AC-02] Bounded read-only triage
- **Given** an explicit invocation with optional scope and no write authority
- **When** a maintainer checks a recurring question
- **Then** show zero to five ranked groups by default with actor, risk, evidence, destination and wording, disclose limits and write zero files.

Per global/intent/documents-in-development Priority, spend effort locating one owner even if a link suffices.
The default bound is an assumption to limit review cost. Explicit scope wins.

### [AC-03] Human decisions
- **Given** a broad lookup misses a trade-off or only a one-off exception is known
- **When** the agent checks the actor, entry, namespace, mode, original clauses and replacements
- **Then** propose zero duplicate or inferred decisions and hold unresolved leads separately.

Per global/intent/recurring-decisions Priority, retain a human answer for later cases once, with its cost and
freedoms. Existing technical rationale remains valid. Accept the extra discovery effort.

### [AC-04] Findings and practical guidance
- **Given** a narrow benchmark, an already explained empty trace and a missing recovery route
- **When** the agent challenges each candidate against current sources
- **Then** infer no general speed claim, add no redundant design and suggest one row for the verified symptom.

Per global/intent/docs-knowledge Priority, require reusable evidence in its original sense with limits, even
when that rules out a finding. Leave project adoption separate. Use a second pass if independent review is unavailable.

### [AC-05] Selective application
- **Given** a misleading warning summary, a defect and authority to edit the summary
- **When** the agent refreshes sources and follows the project workflow
- **Then** correct only the stale summary, report the defect and repeat the lookup from the entry with different wording.

Per global/intent/documentation-drift Priority, spend effort checking the decision in force. Hold conflicts and
changed evidence for the affected action. Keep project approvals intact. Verification methods follow local tools.
