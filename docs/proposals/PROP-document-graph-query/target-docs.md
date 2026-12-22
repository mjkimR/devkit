---
id: PROP-document-graph-query-target
title: Living Spec targets for document-graph-query
status: draft
proposal: PROP-document-graph-query
created_at: 2026-12-22
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/development/reference/docs.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
  - file: docs/architecture/ARCH-05-2-components.md
---

# [Blueprint] PROP-document-graph-query — Query document relationships with read-only Cypher

## 1. System Capabilities Plan

### `CAP-DOCS-document-model` §3.3

1. **Graph projection**: WHEN building a document graph, the projector MUST use the document index built from Markdown for identity and reference resolution.
2. **Graph citation identity**: Each indexed occurrence MUST retain the source ID and path, field, position, written target, source rule and target fragment where present.
3. **Graph target resolution**: IF a document or rule lacks a unique resolution, THEN the graph MUST report the failed level and reason without selecting a candidate at that level.
4. **Declared dependency**: The graph MUST classify explicit milestone and Unit prerequisites as `DEPENDS_ON` and all other indexed references as `REFERENCES`.
5. **Graph supersession**: The graph MUST project decision supersession separately as `SUPERSEDES` with the scope and statement evidence of §3.3a of `CAP-DOCS-document-lookup`.

### `CAP-DOCS-document-lookup`

1. **Graph discovery**: WHEN asked for the graph schema, the CLI MUST report the supported labels, relationships, properties, filters, query syntax, limits and a parameterized example.
2. **Read-only query**: The graph MUST accept only one statement in its bounded read-only Cypher subset with no mutation or external I/O.
3. **Bound parameters**: The query interface MUST pass parameter values as data separate from the statement.
4. **Execution budget**: IF query execution exceeds the published work budget, THEN the CLI MUST abort with exit `2` and no partial result.
5. **Bounded traversal**: WHEN a result exceeds the row or byte ceiling, the CLI MUST mark the complete records it returns as truncated.
6. **Optional engine**: IF the graph engine is absent or incompatible, THEN ordinary document lookups and rules MUST remain usable.
7. **Graph selection**: The graph MUST apply namespace and history selection after repository-wide resolution, defaulting to current documents in all namespaces.
8. **Directed paths**: WHEN tracing incoming or outgoing paths, the CLI MUST preserve distinct paths within the requested depth in order of length then directed hop keys.
9. **Rule seed**: WHEN a path starts at a rule, the CLI MUST apply the rule semantics of `CAP-DOCS-document-lookup#rule-refs` at the first hop and join later hops by document.
10. **Review summary**: The CLI MUST count each occurrence once per directed source, relation and target combination, including both rule fragments and distinguishing colliding source paths.
11. **Citation detail**: WHEN an agent expands a grouped hop, the CLI MUST expose every contributing occurrence in source order across bounded pages.
12. **Changed evidence**: IF the evidence behind a handle changes, THEN the CLI MUST refuse expansion with exit `2` and a fresh traversal command.
13. **Cypher rows**: WHEN running raw Cypher, the CLI MUST preserve the requested columns and row multiplicity within the result limit.
14. **Cypher depth**: WHEN a directed pattern has a variable length, the query interface MUST require finite positive bounds within the published total hop limit.
15. **Engine availability**: IF the optional engine is absent or incompatible, THEN the CLI MUST report its installation remedy with exit `2` for engine-dependent commands.
16. **Namespace filtering after resolution**: Replaces **Namespaces ignored for identity**. The CLI MUST resolve IDs repository-wide for `resolve`, `refs` (including `--supersedes`) and `graph`, allowing only `list`, `search` and graph views to narrow results by namespace.
17. **Oversized citation**: IF a citation alone exceeds the detail budget, THEN the CLI MUST count a marked source locator with path, field, line, column and character span as one returned occurrence for paging.

## 2. Use Cases Plan

Use `UC-find-the-right-documents` steps 3–5 to check that an agent can follow references to the relevant
source passage. Keep the human flow in `UC-read-formal-document` and its screens unchanged.

## 3. Architecture & Decision Impact

Add the optional graph extra to `ARCH-05-1-containers` and the documents feature entry in
`ARCH-05-2-components`. Keep the CLI behind the documents use case. The repository manages the
private database. Existing feature edges suffice. `PADR-document-graph-projection` records the decision.

## 4. Development Conventions & Governance

Add `docs graph` to the `CAP-HARN-command-mount` §4.2 catalog and the package README.
In `docs/development/reference/docs.md`, document discovery, paths, detail and query with parameters,
paging, bounds, JSON, error codes and remedies. Follow `ARCH-08-1-agent-output`,
`CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`. Use exit 0 for successful results
including marked truncation. Use exit 2 for invalid or refused requests, expired evidence,
incompatible engines and exhausted execution budgets.

## 5. System Before & After Comparison

Today an agent joins one-hop counts manually. With the graph, trace two paths to the same document
and expand two occurrences of the same rule citation on one line. Assert separate columns at that line.
Include history and all namespaces. Sum `REFERENCES` and `DEPENDS_ON` once per partner across
fragments and compare both directions with `CAP-DOCS-document-lookup` §3.3. Check `SUPERSEDES`
separately against §3.3a. Test an ADR and a PADR replacing the same ADR. Match all outgoing entries
and compare incoming results by distinct ADR source. Show the proposed replacement separately.
Compare full sets before applying output limits. Test an alias collision across namespaces before
narrowing the view. Check that an oversized locator advances the page and recovers the exact text.

## 6. Formal Responsibility Impact and Maintenance

- **Domain.** `CAP-DOCS-document-model` §3.3 owns occurrence and relation meaning. Update the
  field mapping when reference parsing changes. Test alias collisions, invalid fragments and missing targets.
- **Design.** `ARCH-05-2-components` identifies the repository owner. Keep handle derivation and
  the projection in that source. Rebuild the same fixture twice and compare ordered evidence.
  No database survives the invocation or serves as interchange.
- **Operations.** `CAP-DOCS-document-lookup` owns availability. Keep the install remedy in the
  reference aligned with the optional extra. Check schema discovery and ordinary lookup without it.
  The command owns the reader lifetime, so there is no service recovery procedure.
