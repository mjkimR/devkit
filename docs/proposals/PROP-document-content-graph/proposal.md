---
id: PROP-document-content-graph
title: Trace structured content through UX interactions
summary: "Connect content items, use case steps and state transitions to the document graph so authors can derive UX matrices from a single declaration."
status: draft
created_at: 2026-12-22
target_area: capabilities/documents/
priority: medium
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-document-graph
depends_on: [PROP-document-graph-query, PROP-document-graph-refresh]
boundaries:
  owns:
    - docs/capabilities/documents/
    - docs/development/reference/docs.md
    - packages/devkit-docs/
    - docs/capabilities/governance/
    - docs/ux/viewer/
    - docs/steering/ux-objects.md
  excludes:
    - scripts/affected_tests.py
    - extensions/devkit-viewer/
    - packages/devkit-agt/
    - docs/decisions/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-document-content-graph] Trace structured content through UX interactions

## 1. Background & Hypothesis

Extend document traversal and incremental refresh to structured content. An incoming link
to `UX-read-supporting-artifact` identifies a source document. It cannot by itself tell an agent which
control the user activated, in which state, or which use case step the action serves.

In `UX-browse-formal-documents` and `UX-formal-document-relations` §4, “Open supporting file” serves
`UC-read-formal-document` step 5 and moves from `populated` to `loading`. Both actions share a destination.
Their source context differs. The interaction parser retains step and target information
(`packages/devkit-docs/src/devkit_docs/features/governance/services/ux.py:143`, lines 395–405).

If each interaction has one authored source, an agent can traverse both paths and derive a matrix without
asking authors to edit every row in a separate register.

## 2. Technical Spike Questions

- **Q1.** Which content items already have a stable key? Compare the existing table with an explicit local
  anchor for ambiguous items. Move a paragraph and rename a visible label to test identity stability.
- **Q2.** How should a query distinguish a local update, a terminal action such as `back`, an unresolved
  destination and a cross-screen transition? Check the cases in `CAP-GOV-spec-rules` for UX links and coverage.
- **Q3.** Can the same facts generate both an element-by-action matrix and a step-by-element matrix?
  Change one interaction and compare both projections with a clean rebuild.

## 3. Proposed Design & Impact

Use the existing Content, States and Interactions sections first. Qualify local identifiers with their owning
document. Connect an interaction to its trigger, source and resulting states, step, capability and destination
when present. Keep feedback and source coordinates on the occurrence. Link shared elements by their existing
document IDs. Preserve separate occurrences for the two entry routes above.

When prose cannot identify a content item uniquely, surface that gap. Pilot an explicit local key only where
it disambiguates a real link. Keep the object register's role guidance in prose. Derive matrix cells from the
same facts that power Cypher and expose the source row behind each cell. A matrix is a query result.

Reuse the governance parser through the existing governance-to-documents dependency direction
(`.devkit/architecture.toml:93`–94). Keep documents independent of governance. Introduce no new feature edge.

**Scope excluded.** No wholesale document conversion, inferred prose semantics, mandatory ID per paragraph,
viewer redesign, graph editor, or changes to runtime UI behavior.

## 4. Lifecycle & Retirement Criteria

Show both routes to the supporting file with distinct sources and the same step. Verify empty, terminal,
global and missing targets without inventing links. Remove one action and check that only its relationships
and matrix cells disappear. Preserve document-level results and existing UX checks when the projection is off.
