---
id: PROP-project-steering-reading
title: Read project Steering before framing design options
summary: Give people and agents the project goals before they compare designs while keeping routine tasks lightweight.
status: reviewing
created_at: 2026-12-26
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-human-decisions
task_kind: feature
decomposed_from: PROP-steering-and-intent-hierarchy
workflow: sdd-proposal
---

# [PROP-project-steering-reading] Read project Steering before framing design options

**Purpose.** People and agents choosing a design read the project's direction before comparing options. Routine fixes stay lightweight.

## Request

### Read project Steering before shaping a design

Keep a single, flat `docs/direction/steering/` directory at the project root. Let maintainers write short,
free-form Markdown about the product's purpose, long-term goals, design philosophy, principles and non-goals.
Keep glossaries, style references and other background in `reference/background/` for reading on demand.
Keep recurring trade-offs, accepted costs and open choices in Intent. A goal can point to those records.
Reading a goal grants no authority to change a commitment or expand the task.

Have the agent responsible for direction read every Steering document in full before framing options.

- In SDD, read at the start of proposal Planning. For direct specification or a design question that arises
  during Development, read before choosing or revisiting a direction.
- In Adaptive, read at the outset when the user delegates an outcome, before defining success or choosing
  a first experiment. For a specific action, read when it first requires design judgment. A routine fix can
  proceed directly. If the fix reveals a choice about public behavior, read before comparing alternatives.
- Reuse the reading in the same context. Refresh changed sources and read again after context loss.
  Keep work on a settled design lightweight. Avoid a new Adaptive phase, approval gate or blanket loading
  for every worker. Measure the added reading on a delegated goal and a routine fix before proposing a cap.

## Rationale

A planner may miss a project's direction by deciding which summaries matter before framing the options.
Loading every reference for every role also costs context. Separate concise project direction from detailed
reference material and read it at the point where it can affect the design.

Reconcile `ADR-steering-documents`, `ADR-purpose-grouped-docs` and `ADR-intent-records` with the authority
limits in `ADR-human-decision-authority`. Check existing paths and callers against `CAP-DOCS-document-model`
§3.1 and `CAP-DOCS-document-lookup` §§3.10–3.11. Account for existing project, package and area Steering
and preserve the sources of settled choices when changing their representation.

## Non-Goals

Intent selectors and links between purposes belong to `PROP-intent-applicability-and-purpose`.
This work can proceed independently.

## Evidence

The user chose to split ~~PROP-steering-and-intent-hierarchy~~ at `b03b4ae3e229fcb0b4e6ab47d5f2bde8f607d169`.
Read the original request in `docs/work/proposals/PROP-steering-and-intent-hierarchy/materials/pickup.yaml` and the Scout findings in
`envelopes/scout-01.yaml` under that proposal at the same revision.
The local copies in `materials/` preserve the comparisons and an unreviewed design candidate.
Recheck the evidence during Planning. The split settled no design choice.
