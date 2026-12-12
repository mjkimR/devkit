---
id: FB-boundaries-cannot-name-new-top-level-roots
title: Proposal boundaries cannot name a new top-level directory
scope: repo
kind: friction
category: instruction-conflict
target: RULE-proposal-boundaries
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-11
---

# [FB-boundaries-cannot-name-new-top-level-roots] Proposal boundaries cannot name a new top-level directory

## 1. Friction / Question (friction, question)

- **Context**: A Planning turn for a layout proposal whose Development creates new top-level directories (`libs/`,
  `bundles/`, `extensions/`) at the repository root.
- **Expectation**: The rule's remediation says to name a path that Development will create by its nearest existing
  parent directory, and to name the new path in the proposal text.
- **Actual**: The nearest existing parent of a new top-level directory is the repository root. No `owns` entry can
  name the root without owning everything, and naming the new directories gives one `RULE-proposal-boundaries`
  warning per entry ("names no existing directory").
- **Workaround (or Interpretation Chosen)**: The new roots were left out of `boundaries.owns`. The proposal text says
  that Development creates them, filled only by moves out of an owned directory (`packages/`).
- **Suggestion**: Accept an `owns` entry for a not-yet-existing top-level directory when the proposal text names it,
  or document that a new top-level path is covered by the owned source directory it is moved from.

## Disposition

- **Disposition (resolved)**: `SPEC-layout-feedback-followups` documented the convention instead of accepting a
  missing entry (which would change the form `ADR-proposal-acceptance` fixed): the repository root is never an entry;
  a new top-level directory stays out of `target_area` and `boundaries.owns`, is named in the proposal text, is
  covered by the owned directory its content moves from when filled only by moves, and goes into Development's
  `_Boundary:` entries. The rule remediation, its guide, `CAP-GOV-spec-rules` §3.12 and `CAP-DLV-proposal-planning`
  state it. Verified by a new rule test, the spec's code review (review-01, reverify-01) and `just test-affected`.
