---
id: SPEC-document-content-graph
title: Trace structured content through UX interactions
summary: Connect content items, use case steps and state transitions to the document graph so authors can derive UX matrices from a single declaration.
status: in-progress
created: 2026-12-22
depends_on:
  - SPEC-document-graph-query
  - SPEC-document-graph-refresh
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup, CAP-DOCS-docs-bundle, CAP-GOV-spec-rules]
related_usecases: []
workflow: sdd-spec-feature
---


# [SPEC-document-content-graph] Trace structured content through UX interactions

## 1. Problem Statement & Motivation

Handed off from proposal PROP-document-content-graph on 2026-12-22.
- **Preserved Materials**: `docs/materials/2026-12/20261222-document-content-graph`
- Target Docs Blueprint: `PROP-document-content-graph-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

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

## 2. User Stories

- **US-1** As a UX author I want to declare an item once and see which actions and steps it serves.
- **US-2** As a reader I want to compare incoming routes, then recover exact evidence without rereading repeated paths.
- **US-3** As a query author I want the same occurrences and selection in both interfaces.

## 3. Non-Goals

**Scope Excluded** includes UI changes, bulk conversion, inferred links, a new cache or dependency, changes to governance policy, ordinary JSON or citation semantics, and new traversal or query budgets.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Read once
- **Given** optional item keys, escaped bars, aliases and multiple step pairs
- **When** indexing UX rows and use cases
- **Then** preserve exact cells, spans and all pairs, associate only one explicit local match and retain current governance diagnostics.

### [AC-02] Preserve evidence
- **Given** valid, absent, global, malformed or ambiguous bindings
- **When** projecting rows
- **Then** preserve each occurrence with endpoints and reasons per §5, including capability fragment errors. Drop a row with any filtered resolved endpoint.

### [AC-03] Query
- **Given** the optional engine
- **When** discovering and querying the graph
- **Then** expose the typed links in §5 with matching row identity and scalar evidence under existing limits. Keep ordinary queries independent of content parsing.

### [AC-04] Compare routes
- **Given** an incoming or outgoing UX seed without an engine
- **When** listing either matrix or following its handles
- **Then** group, order, count and page per §5. Reject explicit depth, a resolved non-UX seed and stale handles with exit 2 and ARGUMENT_INVALID.

### [AC-05] Keep text compact
- **Given** repeated paths and rows
- **When** reading default text
- **Then** retain full handles, IDs, direction, distinct route facts and access to evidence. Print a repeated unambiguous physical path once per ordinary paths response. Retain disambiguating paths and existing JSON.

### [AC-06] Rebuild
- **Given** a deletion, move or cited-step edit
- **When** refreshing citations and rereading
- **Then** match clean projection, matrices and detail on captured inputs without changing the persisted format.

## 5. Agreed behavior

#### Planning decisions

Use the shared occurrence model in `ADR-ux-interaction-occurrences`. Extend the read-only graph
from `SPEC-document-graph-query` in memory. Keep the three-hop limit and the optional engine.
Prefer inspectable routes over a faster answer that discards distinguishing fields.
The decisions directory is in scope only to replace the four draft references in the decision
promoted from `ADR-ux-interaction-occurrences`. Exclude all pre-existing decisions.

- **Author once.** Keep the seven columns. An optional suffix `{#item:files}` on a Content list item
  declares a key. A Trigger ending in `{item:files}` selects it within that UX document.
  Use lower-case ASCII slugs starting with a letter, followed by letters, digits or single internal
  hyphens. Recognize one final space-separated marker outside code or examples. Strip a valid selector
  only from the display trigger. Retain the authored cell. A missing selector, invalid selector,
  missing declaration or duplicate declaration leaves the association unresolved with a reason.
  Never infer a link from order, matching labels, or the object register.
- **One parser.** Move the shared step and table readers from governance into the documents feature.
  Preserve raw cells, positions, escaped bars and all declared step pairs. Let governance keep its
  agreement, coverage and warning decisions under `CAP-GOV-spec-rules`. No new feature dependency.
- **One occurrence per row.** Use the indexed source ID, physical path and row span. Keep From and To
  as written labels. Resolve UX, use case and capability IDs against the full index. Bind a step by
  the resolved use case and its unique main or extension key. Preserve written values and explain
  missing, ambiguous, malformed and wrong-kind references without fabricating a link.
  Use indexed references inside the Capability cell. For each citation keep its written spelling,
  physical endpoint, fragment and rule error under `CAP-DOCS-document-model#graph-target-resolution`.
  A missing, ambiguous or invalid fragment retains its resolved capability. Preserve this evidence
  on `USES_CAPABILITY` and in detail. Leave blank capability cells without a link.
  Distinguish `global: <reason>`, an empty Step and a malformed Step. Keep empty Target, terminal
  `back`, `close` or `end`, unresolved and resolved destinations distinct.
- **Read-only Cypher.** Expose `Document-[:HAS_INTERACTION]->Interaction` and the row's outgoing
  `ON_ITEM`, `SERVES`, `TARGETS` and `USES_CAPABILITY` links to `ContentItem`, `Step`, UX and
  capability documents respectively. A Step carries the canonical use case ID, path and key.
  A ContentItem carries the source document ID, path and key. Retain source locators on nodes
  and authored evidence on links. Keep reasons for absent links on the occurrence.
  Extend schema discovery, validation and isolated serialization together. Load content only for
  content vocabulary or matrix reads. No extra `REFERENCES` edges.
- **Selection.** Resolve before filtering. Exclude rows with a filtered owner or resolved endpoint
  from both presentations, including their detail. Inherit the owner's visibility for local nodes.
  Distinguish unresolved endpoints from filtered ones.
- **Matrices.** Add `--matrix element-action|step-element` to `docs graph paths ID`.
  On a UX seed, `out` selects its rows and `in` selects rows targeting it. Use the selected
  rows directly, without expanding other paths. Reject a non-UX seed or explicit depth in this mode.
  Derive both sparse matrices before paging. Element/action uses physical source and display trigger.
  Step/element uses resolved use case plus step key and physical source. Include a row once per
  distinct step, or in a marked global, absent or unresolved bucket for each applicable gap.
  In either cell, separate routes by item or association failure, trigger, step bindings,
  transition, destination and capability citations including each fragment and rule error.
  Count distinct row occurrences per route.
- **Inspect.** Emit a record per distinct route, ordered by matrix coordinates then route fields,
  using canonical IDs and physical paths to break ties. Each record carries its count and a
  `docs graph detail HANDLE` handle. Following every record of a cell recovers all its rows.
  Page records and source-ordered detail with `--offset`, `--limit`, graph byte limits and a next
  command. Bind handles to the selection, matrix, seed, direction, route and complete evidence.
  Reject stale handles with exit 2 and `ARGUMENT_INVALID`. Mark oversized data omitted, keeping a
  usable handle in the matrix and path, line and span in detail.
- **Freshness.** Rebuild interaction facts from the same input texts used to build the index.
  Keep the `SPEC-document-graph-refresh` baseline and change report citation-only.
  No content cache, new snapshot selector or additional Git report. Compare in-memory projections
  on captured inputs in tests. Ordinary paths, detail, refs and document-only queries stay compatible.

**Scope excluded.** No bulk conversion, required keys, inference from prose, separate state graph,
new dependency, GraphQL API, database service, graph editor, viewer or UI change. Code traversal
remains limited to declared entrypoints and collected evidence. Existing decisions stay in force.

### 4. Lifecycle & Retirement Criteria

Use the single fixture in `MAT-document-content-graph`. Verify both matrices and the bounded query
agree on occurrence identity and every expanded row. Cover optional key resolution, repeats,
global actions, missing targets, view filters, stale evidence and paging with fixture variations.
Run the matrix and detail checks without the engine. Exercise the query with the optional engine.

Delete one source row. After `docs graph changes --refresh`, verify only the other route remains
for that destination. Compare the full occurrence set, both matrices and detail with a clean build
of the same inputs. Repeat the parity check for a move and an edit to the cited step in an
otherwise untouched route. Run the existing citation and UX rule regressions.

Have one independent reviewer inspect the worked result once. Record informal fidelity, clarity and information density
scores from 1 to 5 with a brief critique of repetition and the next useful read, including the ordinary path sample. Use no score threshold, repeated trials or timing target.

