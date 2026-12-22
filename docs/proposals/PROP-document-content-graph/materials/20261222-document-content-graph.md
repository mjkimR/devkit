---
id: MAT-document-content-graph
title: Two routes to a supporting file
created_at: 2026-12-22
---

# [MAT-document-content-graph] Two routes to a supporting file

At `4f20ad026`, `uv run devkit docs graph paths UX-read-supporting-artifact --direction in --format json`
returned two UX sources, one `REFERENCES` occurrence each. Both rows below cite
`UC-read-formal-document` step 5 and `CAP-VIEW-repository-viewer`. Neither selects a content item.

| Element | Row | Feedback |
| --- | --- | --- |
| `UX-browse-formal-documents` | 57 | Path/source context |
| `UX-formal-document-relations` | 49 | Parent-relative path and selected source retained |

### Evidence and alternatives

The scout found that both routes can be distinguished by element. A key is useful only to follow
a control independently. The register lists actions by role and cannot identify either file.
In `packages/devkit-docs/src/devkit_docs/features/governance/services/ux.py:329–405`, the reader
splits escaped cells, finds multiple steps and maps empty and unresolved targets to the same value.
Preserve the original target for the graph. Keep the governance interpretation unchanged.
`.devkit/architecture.toml:92–95` permits governance to use documents.

The following comparison is the planner's. The user settled shared, inspectable relationships.

| Option | Immediate work | Consequence |
| --- | --- | --- |
| Minimal join of existing citations | Join a source and destination in Cypher | No trigger or transition in `docs graph schema`. Multiple actions cannot be reconstructed from the hop count. |
| Separate matrix parser | Read the tables in a report | Duplicates step recognition and target resolution. Cypher lacks those facts. |
| Shared row projection | Factor the structural reader and serialize typed nodes and links | One parser and one occurrence per row. Removing the optional view requires no data migration. |

The graph paths below are relative to `packages/devkit-docs/src/devkit_docs/features/documents/`.
`models/graph.py:7–16` and `docs graph schema` limit a query to three hops and scalar outputs.
`repositories/cypher.py:50–66` serializes two endpoint kinds. Add typed content serialization
behind the existing reader. Keep the document-only projection of `repositories/graph.py:25–42`
and the source reuse in `repositories/graph_projection.py:45–83` independent of those nodes.
The saved baseline contains only citation facts, as `DESIGN-document-graph-refresh` specifies.

### One worked fixture for Development

These are expected results for the proposed interface. Use the two rows above in one small fixture.
List `docs graph paths UX-read-supporting-artifact --direction in --matrix element-action`.
Change only the matrix name to `step-element`. The action is “Open supporting file”, the transition
is `populated` → `loading` and the destination is the seed. Each source contributes one route.

| Matrix | Row | Column | Count | Item |
| --- | --- | --- | --- | --- |
| element-action | `UX-browse-formal-documents` | Open supporting file | 1 | No selector |
| element-action | `UX-formal-document-relations` | Open supporting file | 1 | No selector |
| step-element | `UC-read-formal-document` 5 | `UX-browse-formal-documents` | 1 | No selector |
| step-element | `UC-read-formal-document` 5 | `UX-formal-document-relations` | 1 | No selector |

Bind `$id` to `UX-read-supporting-artifact`. This two-hop read recovers the same occurrences.

```cypher
MATCH (i:Interaction)-[:TARGETS]->(:Document {id: $id})
OPTIONAL MATCH (i)-[:SERVES]->(s:Step)
RETURN i.source AS element, i.occurrence AS row_id, i.trigger AS action,
       s.key AS step_key, i.feedback AS feedback ORDER BY element, row_id
```

For the keyed variation, append ` {#item:files}` to the first element's support-links bullet and
` {item:files}` to its Trigger in the fixture only. Follow the item with the same query by adding
`OPTIONAL MATCH (i)-[:ON_ITEM]->(c:ContentItem)` before RETURN and `c.key AS item` to its columns.
Only the first route has an item. Rename or move the bullet, then duplicate its key.
The binding survives the first edit and becomes ambiguous on duplication.

On otherwise identical rows cite `CAP-VIEW-repository-viewer#supporting-reads` and
`CAP-VIEW-repository-viewer#bytes-and-formats`. Expect two routes in the same cell. Remove the first
rule in the fixture only. Its link still reaches the same document with the written fragment and
a missing-rule error. Check both routes and the Cypher link properties against expanded evidence.

Duplicate one row with different feedback. Its count becomes two. Page the handle one row at a time
and check both feedback values. Removing the duplicate restores the original pair. Remove the first
route and check that both matrices and the query retain only the second. A reviewer scores the
worked result once for fidelity to the authored rows and clarity of the next useful read.
