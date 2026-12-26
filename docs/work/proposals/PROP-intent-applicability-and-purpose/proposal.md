---
id: PROP-intent-applicability-and-purpose
title: Find applicable Intent and trace broader purposes
summary: Explain each applicable choice and its sources separately from the wider purposes it serves.
status: reviewing
created_at: 2026-12-26
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-human-decisions
task_kind: feature
decomposed_from: PROP-steering-and-intent-hierarchy
workflow: sdd-proposal
---

# [PROP-intent-applicability-and-purpose] Find applicable Intent and trace broader purposes

**Purpose.** A planner can find every applicable trade-off, explain why it applies and follow it to wider goals. A link to a goal grants no additional authority.

## Request

### Keep two independent relationships between Intent records

1. **Applicability.** Collect every project, package and feature Intent that covers the work and matches the
   situation and mode. A feature can receive all three without linking them as semantic parents. Preserve
   each applicable decision and its source. A narrower match can exercise delegated discretion. It cannot
   override a commitment by specificity alone. Surface conflicts that the governing decisions leave unresolved.
2. **Purpose.** Let an Intent explain which broader intents it advances. Allow multiple parents across files
   and areas, forming a directed acyclic graph. Keep each record in one place. A parent link explains purpose
   without extending applicability. A shared path implies no parent link.

### Try file selectors and links in the text

Evaluate workspace-relative path globs in Intent frontmatter and explicit parent references in the body.
Keep the existing `Scope: adaptive` or `Scope: explicit` mode separate. The example below sketches the
feature record's additions. Choose the spelling and reference granularity in Planning.

```markdown
---
paths:
  - "packages/shop/src/cart/**"
  - "packages/shop/tests/cart/**"
---

## Purpose

This choice advances `global/intent/accessible-checkout` and `shop/intent/clear-prices`.
```

For `packages/shop/src/cart/total.py`, demonstrate that separate records matching `**`, `packages/shop/**`
and `packages/shop/src/cart/**` all contribute. A sibling feature receives only the first two.
Show the same choice once per application when several paths match. Preserve the reasons for each match.
Test overlapping patterns that cross package boundaries and incompatible modes.

Show how a planner finds applicable Intent before any file is known, using a feature, package or subject.
Compare this with explicit `Applies` links. Preserve existing records without globs and the package limits
on `Refines`. Keep the literal path contract of `devkit docs list --file` intact.

### Explain a result from its source passages

Start with `devkit docs choices` and the passage identities in `DESIGN-choice-identity`. Evaluate exposing
Intent records, their selected passages and parent links through `devkit docs graph query`, following the
content model used for UX interactions and use-case steps. Show which records apply, why each matched and
which goals a passage advances. Distinguish a declared parent link from an ordinary citation.

Test a shared ancestor reached twice, a missing parent, a cycle and a chain longer than the graph query's
three-hop limit. Keep complete applicability lookup available without the optional Cypher engine.
Compare authoring and moving a record with and without graph support before settling the design.

## Rationale

A directory tree can give an Intent one home, but a checkout decision can serve both accessibility and price
clarity. Deriving coverage separately lets a maintainer change where a decision applies without rewriting
its rationale or copying it into every feature.

Reconcile `ADR-steering-documents`, `ADR-purpose-grouped-docs` and `ADR-intent-records` with the authority
limits in `ADR-human-decision-authority`. Check existing paths and callers against `CAP-DOCS-document-model`
§3.1 and `CAP-DOCS-document-lookup` §§3.10–3.11. Account for existing project, package and area Steering
and preserve the sources of settled choices when changing their representation.

## Non-Goals

Steering placement, reading triggers and migration of scoped values belong to `PROP-project-steering-reading`.
This work can proceed independently.

## Evidence

The user chose to split ~~PROP-steering-and-intent-hierarchy~~ at `b03b4ae3e229fcb0b4e6ab47d5f2bde8f607d169`.
Read the original request in `docs/work/proposals/PROP-steering-and-intent-hierarchy/materials/pickup.yaml` and the Scout findings in
`envelopes/scout-02.yaml` under that proposal at the same revision.
The local copies in `materials/` preserve the comparisons and an unreviewed design candidate.
Recheck the evidence during Planning. The split settled no design choice.
