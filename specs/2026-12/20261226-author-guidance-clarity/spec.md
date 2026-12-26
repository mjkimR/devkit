---
id: SPEC-author-guidance-clarity
title: Keep author guidance concise and preserve proposal exclusions
summary: Give authors room for essential guidance and show how to carry exclusions into a spec without changing handoff semantics.
status: in-progress
created: 2026-12-26
related_capabilities: [CAP-DOCS-documentation-ownership, CAP-DLV-proposal-authoring, CAP-DLV-proposal-planning, CAP-DLV-proposal-handoff, CAP-HARN-agent-guidance]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-author-guidance-clarity] Keep author guidance concise and preserve proposal exclusions

## 1. Problem Statement & Motivation

**Purpose.** An author can find essential instructions and carry explicit scope exclusions into a spec.

The shared writing instruction has only 12 bytes free. A proposal author can also lose an exclusion from
the spec's scope by nesting it under Proposed Design & Impact. Handoff keeps that text in notes.

## 2. User Stories

- **US-1** As a documentation maintainer I can add guidance without trimming unrelated instructions.
- **US-2** As a proposal author I can see where to put exclusions that govern implementation.

## 3. Non-Goals

**Scope Excluded** Changing the size limit, reading conditions, required sections, parser or handoff rules.
Decision sources for acceptance criteria remain with `PROP-decision-handoff`.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Keep the writing guidance within budget

- **Given** the 12,276-byte instruction and its 12,288-byte limit
- **When** repeated instructions are shortened
- **Then** required guidance and reading conditions remain intact. Report the measured headroom under the unchanged limit.

### [AC-02] Make optional exclusions visible

- **Given** a new proposal and the annotated template
- **When** an author looks for a way to exclude work
- **Then** both show the optional level-two `## Non-Goals` form without adding a mandatory section.

### [AC-03] Preserve the existing handoff

- **Given** a level-two exclusion, a nested exclusion and a proposal without exclusions
- **When** each is handed off
- **Then** the first reaches spec Non-Goals, the second under Proposed Design & Impact remains in carried notes and the third succeeds. Keep the parser unchanged.

## 5. Source feedback

- `FB-living-spec-writing-at-size-limit` covers redundant wording under the 12,288-byte limit.
- `FB-nested-non-goals-miss-the-spec-section` covers the optional heading in the scaffold and template.
