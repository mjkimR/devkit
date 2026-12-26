---
id: PROP-author-guidance-clarity
title: "Keep author guidance concise and preserve proposal exclusions"
summary: "Give authors room for essential guidance and show how to carry exclusions into a spec without changing handoff semantics."
status: draft
workflow: sdd-proposal
created_at: 2026-12-26
task_kind: feature
planning_effort: medium
dev_effort: medium
---

# [PROP-author-guidance-clarity] Keep author guidance concise and preserve proposal exclusions

## Request

Shorten repeated passages in `living-spec-writing.md` while retaining its existing size limit, required instructions and reading conditions. Check the writing guidance tests and report the resulting headroom.

Show authors of `devkit spec proposal new` and readers of the annotated template how to use an optional level-two `## Non-Goals` section. Verify that an exclusion there reaches the spec's Non-Goals section, a nested heading stays in carried notes and a proposal without exclusions still works. Coordinate the shared template with `PROP-decision-handoff`. Keep the parser and the existing required sections unchanged.

## Rationale

Authors have had to shorten unrelated instructions to fit new guidance. A nested exclusion can also survive as a note while disappearing from the scope that governs implementation. Both problems can be addressed at the point of writing without introducing a new mandatory step.

## Source feedback

- `FB-living-spec-writing-at-size-limit`
- `FB-nested-non-goals-miss-the-spec-section`
