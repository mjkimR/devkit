---
id: PROP-steering-and-intent-hierarchy
title: "Read project Steering before design choices and trace applicable Intent"
summary: "Give designers the project's goals before they compare options. Let them find every applicable Intent for a feature and trace the purposes behind it without duplicating files."
status: draft
needs_decompose: true
workflow: sdd-proposal
created_at: 2026-12-26
milestone: MS-human-decisions
task_kind: feature
planning_effort: medium
dev_effort: medium
---

# [PROP-steering-and-intent-hierarchy] Read project Steering before design choices and trace applicable Intent

**Purpose.** People choosing a design can read the project’s direction before framing options, find every applicable trade-off and trace the wider goals it serves. Routine work stays lightweight and a broader purpose does not extend a decision’s authority.

## Request

Give the person or agent choosing a design two answers. Where should the project go? Which settled trade-offs
apply to this feature, and which wider purposes do they serve?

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

A planner may miss a project's direction by deciding which summaries matter before framing the options.
Loading every reference for every role also costs context. Separate concise project direction from detailed
reference material and read it at the point where it can affect the design.

A directory tree can give an Intent one home, but a checkout decision can serve both accessibility and price
clarity. Deriving coverage separately lets a maintainer change where a decision applies without rewriting
its rationale or copying it into every feature.

Reconcile `ADR-steering-documents`, `ADR-purpose-grouped-docs` and `ADR-intent-records` with the authority
limits in `ADR-human-decision-authority`. Check existing paths and callers against `CAP-DOCS-document-model`
§3.1 and `CAP-DOCS-document-lookup` §§3.10–3.11. Account for existing project, package and area Steering
and preserve the sources of settled choices when changing their representation.

## Planning decision

The user chose two independent proposals. Return this draft to Backlog for decomposition.
See `materials/20261226-steering-and-intent-hierarchy-split.md` for boundaries and evidence.
