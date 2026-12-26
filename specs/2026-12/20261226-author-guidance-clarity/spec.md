---
id: SPEC-author-guidance-clarity
title: Keep author guidance concise and preserve proposal exclusions
summary: Give authors room for essential guidance and show how to carry exclusions into a spec without changing handoff semantics.
status: planned
created: 2026-12-26
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-author-guidance-clarity] Keep author guidance concise and preserve proposal exclusions

## 1. Problem Statement & Motivation

Handed off from proposal PROP-author-guidance-clarity on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-author-guidance-clarity`

**Purpose.** An author can find essential instructions and carry explicit scope exclusions into a spec.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Keep author guidance concise and preserve proposal exclusions so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Keep the writing guidance within budget

- **Given** the current guidance and its size limit
- **When** repeated instructions are shortened
- **Then** required guidance and reading conditions remain intact. Report the measured headroom under the unchanged limit.

### [AC-02] Make optional exclusions visible

- **Given** a new proposal and the annotated template
- **When** an author looks for a way to exclude work
- **Then** both show the optional level-two `## Non-Goals` form without adding a mandatory section.

### [AC-03] Preserve the existing handoff

- **Given** a level-two exclusion, a nested exclusion and a proposal without exclusions
- **When** each is handed off
- **Then** the first reaches spec Non-Goals, the second remains in carried notes and the third succeeds. Keep the parser unchanged.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### Request

Shorten repeated passages in `living-spec-writing.md` while retaining its existing size limit, required instructions and reading conditions. Check the writing guidance tests and report the resulting headroom.

Show authors of `devkit spec proposal new` and readers of the annotated template how to use an optional level-two `## Non-Goals` section. Verify that an exclusion there reaches the spec's Non-Goals section, a nested heading stays in carried notes and a proposal without exclusions still works. Coordinate the shared template with `PROP-decision-handoff`. Keep the parser and the existing required sections unchanged.

### Rationale

Authors have had to shorten unrelated instructions to fit new guidance. A nested exclusion can also survive as a note while disappearing from the scope that governs implementation. Both problems can be addressed at the point of writing without introducing a new mandatory step.

### Source feedback

- `FB-living-spec-writing-at-size-limit`
- `FB-nested-non-goals-miss-the-spec-section`

