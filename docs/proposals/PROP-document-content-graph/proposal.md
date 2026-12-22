---
id: PROP-document-content-graph
title: Trace structured content through UX interactions
summary: "Connect content items, use case steps and state transitions to the document graph so authors can derive UX matrices from a single declaration."
status: reviewing
created_at: 2026-12-22
target_area: capabilities/documents/
priority: medium
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-document-graph
depends_on: [SPEC-document-graph-query, SPEC-document-graph-refresh]
boundaries:
  owns:
    - docs/capabilities/documents/
    - docs/development/reference/docs.md
    - packages/devkit-docs/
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

Which actions lead to `UX-read-supporting-artifact`? Phase two extends the document graph with the
Interactions rows that explain each route. For “Open supporting file”, both rows cite
`UC-read-formal-document` step 5. A compact result can show the shared facts once and retain each source.

| Source element | State transition | Source row (§4) |
| --- | --- | --- |
| `UX-browse-formal-documents` | `populated` → `loading` | Line 57 |
| `UX-formal-document-relations` | `populated` → `loading` | Line 49 |

The first row gives “Path/source context” as feedback. The second specifies a parent-relative path
and selected source. Inspecting a row should recover that distinction without expanding every field
in the initial answer. Neither row identifies an individual file.

## 2. Technical Spike Questions

- **Q1.** Which content items have a key that survives a label change or a paragraph move?
  Where would an explicit local key resolve a real ambiguity?
- **Q2.** Which details must stay visible for an agent to distinguish the routes above?
  Can the agent retrieve every contributing row from a grouped matrix cell?

## 3. Proposed Design & Impact

Apply the compact answers and inspectable evidence of `SPEC-document-graph-query` to the existing
Content, States and Interactions sections.

- **Identity.** Reuse document IDs and step keys. Give a content item its own node only when a query
  needs to follow it independently and an authored key identifies it within its document.
- **Occurrence.** Keep each interaction row distinct. Link its declared step, capability and destination.
  Keep trigger, state labels and feedback as fields. Line numbers locate the source in the selected
  snapshot and can change after an edit.
- **Unknowns.** Preserve an ambiguous source item as unresolved. Distinguish an empty target,
  an exit such as `back` and an unresolved target ID. Preserve a global action's reason in place of a step.

Derive element-by-action and step-by-element matrices from the same occurrences as Cypher. Leave the UX
object register's role guidance in prose. Extend the parser that reads the step and target
(`packages/devkit-docs/src/devkit_docs/features/governance/services/ux.py:395`–405).
Keep the existing governance-to-documents dependency direction (`.devkit/architecture.toml:93`–94).
Introduce no new feature edge.

**Scope excluded.** No bulk conversion, inferred links from prose, IDs for every paragraph, code graph,
viewer redesign, graph editor or runtime UI changes.

## 4. Lifecycle & Retirement Criteria

Use the two rows above as a fixture for `SPEC-document-graph-refresh`. Remove one row and verify the
other route remains visible in both matrices. Compare the refreshed result with a clean build.
Disabling content traversal must preserve document lookup and existing UX checks.
