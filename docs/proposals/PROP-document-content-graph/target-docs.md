---
id: PROP-document-content-graph-target
title: Living Spec targets for document-content-graph
status: draft
proposal: PROP-document-content-graph
created_at: 2026-12-22
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/decisions/2026-12/20261222-ux-interaction-occurrences.md
  - file: docs/development/reference/docs.md
---

# [Blueprint] PROP-document-content-graph — Trace structured content through UX interactions

## 1. System Capabilities Plan

### `CAP-DOCS-document-model`

Add the interaction projection beside the graph rules. Document the optional Content and Trigger
suffixes from `PROP-document-content-graph` §3 in the UX interface.

1. **Content identity**: WHEN projecting a Trigger selector, the graph MUST link only the unique matching item declared in the same physical UX document.
2. **Unresolved content item**: IF the selector is absent, invalid, unmatched or ambiguous, THEN the graph MUST retain the row with the association failure reason.
3. **Interaction provenance**: WHEN reading a UX interaction, the graph MUST preserve one distinct occurrence with its source ID, path, line, span and authored cells.
4. **Interaction links**: WHEN resolving step, destination and capability declarations, the graph MUST retain each written reference with its resolved endpoint or failure reason.
5. **Step identity**: WHEN linking a step, the graph MUST use its resolved use case and unique main or extension key.
6. **Interaction destination**: WHEN reading a Target, the graph MUST distinguish empty cells, terminal actions, unresolved targets and resolved UX documents.
7. **Global action**: WHEN an interaction declares a global action, the graph MUST preserve its reason without assigning a step.
8. **Interaction rule citations**: WHEN projecting a Capability cell, the graph MUST retain each indexed capability reference with its written fragment and any rule error alongside the resolved document.
9. **Content isolation**: The graph MUST keep derived interaction links separate from indexed citations and their counts.

### `CAP-DOCS-document-lookup`

Extend §3.10 and the interfaces with the matrix mode of `graph paths`, its `graph detail` handles
and the schema vocabulary in `PROP-document-content-graph` §3. State flags, defaults, order,
scalar properties, text sentinels, JSON keys, paging and error remedies. Existing citation paths
and `graph changes` keep their contracts.

1. **Interaction views**: The graph MUST derive element-by-action and step-by-element matrices and read-only Cypher interaction links from the same occurrences for the selected view.
2. **Interaction selection**: IF the source or a resolved endpoint falls outside the view, THEN the graph MUST exclude that interaction from both presentations.
3. **Matrix direction**: WHEN a matrix is requested for a UX element, the graph MUST select its authored rows for outgoing traversal or rows targeting it for incoming traversal.
4. **Matrix input**: IF a matrix request names a resolved non-UX seed or an explicit depth, THEN the command MUST exit 2 with `ARGUMENT_INVALID`.
5. **Route distinction**: WHEN summarizing a matrix cell, the graph MUST distinguish routes by physical source, item association, action, step bindings, state transition, destination and capability citations including their fragments and rule errors.
6. **Route count**: WHEN counting a route in a cell, the graph MUST count each contributing row once before paging.
7. **Matrix traceability**: WHEN expanding a route handle, detail MUST page all contributing occurrences in source order with their exact cells and source locations.
8. **Matrix evidence change**: IF the selection or any contributing evidence changes, THEN detail MUST reject the handle with exit 2 and `ARGUMENT_INVALID`.
9. **Matrix budget**: WHEN paging matrices or their detail, the graph MUST apply the graph limits with a usable next offset and a handle or source locator for each oversized record.
10. **Engine independence**: Matrix listing and expansion MUST work without the optional Cypher engine.

### `CAP-DOCS-docs-bundle`

1. **Content authoring example**: The UX writing instruction SHOULD show how to associate a repeated action with its source content item using an optional local key.

Include the source instruction in entrypoints. Update the package README and
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/ux-writing.md`.
Load the authoring context before editing the asset and verify synchronized installation.

## 2. Use Cases Plan

Use `UC-read-formal-document` step 5 and its existing UX documents as source evidence only.
The user task, viewer, screens and object register remain unchanged.

## 3. Architecture & Decision Impact

`PADR-ux-interaction-occurrences` records the shared occurrence choice. Repair only its four draft traces
when their rules land. Use the actual promotion path if handoff occurs on a different day. No change to existing ADRs. The architecture search for
graph projection, Cypher, UX, interaction and matrix found the documents feature in
`ARCH-05-2-components` and the optional engine in `ARCH-05-1-containers`. Neither responsibility
moves. The dependency remains governance to documents. Keep output under `ARCH-08-1-agent-output`
and `CAP-HARN-command-mount`. No new mount, service, package, advisory code or feature edge.

## 4. Development Conventions & Governance

Add syntax, matrix and detail examples, query parameters and stale-handle remedies to
`docs/development/reference/docs.md`. Check `RULE-ux-links` and `RULE-ux-coverage` under
`CAP-GOV-spec-rules` against existing diagnostics. Compare aliases, escaped bars, multiple steps,
extensions, global reasons, blank cells and malformed rows. Use the current seven-column reader.

## 5. System Before & After Comparison

The incoming citation summary identifies the two source elements. The interaction summary adds the
action, step, transition and unresolved item status. See `MAT-document-content-graph` for the rows,
expected matrix coordinates and an example query.

## 6. Formal Responsibility Impact and Maintenance

- **Domain.** `CAP-DOCS-document-model` owns the observable key and occurrence contract for
  existing UX and use case concepts. Compare equal keys in different elements and keys after label
  or position changes. No independent lifecycle or shared domain vocabulary changes.
- **Design.** The documents projection and matrix grouping code own the local algorithm. Compare
  complete records from captured inputs with a clean build. `DESIGN-document-graph-refresh`
  covers the citation baseline only. Its format, pairing, handle derivation and publication remain
  unchanged. Keep content out of its persisted nodes and edges.
- **Operations.** The existing lookup advisory covers a stale handle. Reissue the matrix and verify
  replacement detail opens. Missing keys are result data. No new recovery procedure, cache or service.
