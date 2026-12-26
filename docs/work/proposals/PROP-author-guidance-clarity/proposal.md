---
id: PROP-author-guidance-clarity
title: "Keep author guidance concise and preserve proposal exclusions"
summary: "Give authors room for essential guidance and show how to carry exclusions into a spec without changing handoff semantics."
status: accepted
workflow: sdd-proposal
created_at: 2026-12-26
task_kind: feature
planning_effort: medium
dev_effort: medium
---

# [PROP-author-guidance-clarity] Keep author guidance concise and preserve proposal exclusions

**Purpose.** An author can find essential instructions and carry explicit scope exclusions into a spec.

## Request

Shorten repeated passages in `living-spec-writing.md` while retaining its existing size limit, required instructions and reading conditions. Check the writing guidance tests and report the resulting headroom.

Show authors of `devkit spec proposal new` and readers of the annotated template how to use an optional level-two `## Non-Goals` section. Verify that an exclusion there reaches the spec's Non-Goals section, a nested heading stays in carried notes and a proposal without exclusions still works. Coordinate the shared template with `PROP-decision-handoff`. Keep the parser and the existing required sections unchanged.

## Rationale

Authors have had to shorten unrelated instructions to fit new guidance. A nested exclusion can also survive as a note while disappearing from the scope that governs implementation. Both problems can be addressed at the point of writing without introducing a new mandatory step.

## Acceptance Criteria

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

## Source feedback

- `FB-living-spec-writing-at-size-limit`
- `FB-nested-non-goals-miss-the-spec-section`
