---
id: MS-<slug>
title: <Milestone title>
summary: "<The goal and exit condition this milestone owns.>"
status: planned
created_at: <YYYY-MM-DD>
depends_on: []
proposals: []
---

# [MS-<slug>] <Milestone title>

## Goal

Cite the goal in ARCH-01-introduction-and-goals. Use a word-led slug such as `release-1-0`.
State the broad outcome and its purpose.

## Exit condition

State observable phase-level outcomes and capability boundaries. Keep implementation details with the active work.

## Non-goals

- **Scope Excluded**: <what this milestone does not deliver>

## Completion review

Decomposition: pending
Direct proposal work: pending

List direct members in the optional `proposals` field using exact proposal IDs.
Keep each proposal in at most one milestone across all roots. Reserve `depends_on` for milestone prerequisites.

A milestone belongs to one docs root: `docs/` or `docs/packages/<name>/` of a registered namespace. Keep
planned/active milestones at `<docs-root>/work/roadmap/MS-<slug>.md` and done/dropped at
`<docs-root>/_archive/work/roadmap/MS-<slug>.md`; a lifecycle move stays inside that docs root. Keep IDs, aliases and filenames unchanged.
