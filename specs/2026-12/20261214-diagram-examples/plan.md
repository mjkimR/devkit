---
id: PLAN-diagram-examples
spec: SPEC-diagram-examples
---

# Technical Plan for `SPEC-diagram-examples`

## 1. Constitution & Invariant Review

No conflict. The examples explain existing structure and numbered flows. They add no approval or diagram requirement.

## 2. Architecture Overview & Impact

- US-1, AC-01. Share one accessible SVG across the two entry points through relative paths. Check the second
  view against the package relationships in `ARCH-05-2-components`. Use SVG presentation attributes so the
  viewer can remove CSS without losing the layout.
- US-1, AC-02. Show the worktree lifecycle from `ARCH-06-runtime-view` and key handoffs from
  `UC-plan-and-hand-off-a-proposal` and `UC-drive-development-to-integration`. Keep scenario steps authoritative.
- US-2, AC-03. Put selection guidance in the docs bundle instructions, short cues in the optional seed and
  template, and maintain the examples only in devkit. Link to the main branch so authors see current examples.
- The source changes concern Markdown and illustrations only. No design mechanism or data format, domain
  concept or lifecycle, operational symptom or recovery path changes. Verify these bounds against the diff.

## 6. Verification & Test Plan

Check image paths and XML, inspect rendered diagrams for legibility, compare interactions with numbered steps,
and inspect the bundle for public links and absence of sample graphics. Run `uv run devkit sync --check`,
`uv run devkit rules check` and repository verification on the combined changes.
