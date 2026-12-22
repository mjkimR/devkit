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
  - file: docs/architecture/ARCH-05-2-components.md
---

# [Blueprint] PROP-document-graph-query — Query document relationships with read-only Cypher

## 1. System Capabilities Plan

### `CAP-DOCS-document-model` §3.3

1. **Graph citation identity**: WHEN projecting a citation, the document graph MUST retain its source ID, field, location, written target and any source and target rule IDs.
2. **Graph target resolution**: IF a written target has no unique resolution, THEN the graph MUST preserve the unresolved reason without choosing a destination.
3. **Graph relation meaning**: The graph MUST distinguish ordinary citations from decision supersession.
4. **Declared dependency**: The graph MUST label a relationship as a dependency only when the source declares a prerequisite.

### `CAP-DOCS-document-lookup`

1. **Graph discovery**: WHEN asked for the graph schema, the CLI MUST report the supported labels, relationship types, properties and query limits.
2. **Read-only query**: IF a query requests mutation or external I/O, THEN the query interface MUST reject it before any side effect.
3. **Bounded traversal**: WHEN a graph result exceeds the output limit, the CLI MUST mark the result as truncated.
4. **Optional engine**: IF the graph engine is absent, THEN existing document lookup commands MUST remain usable.
5. **Review summary**: WHEN summarizing a path, the CLI MUST show a separate occurrence count for each directed source, type and target combination, including any rule fragments on both endpoints.
6. **Citation detail**: WHEN an agent expands a grouped relationship, the CLI MUST expose every contributing citation and its location.
7. **Cypher rows**: WHEN running raw Cypher, the CLI MUST preserve the requested columns and row multiplicity within the result limit.

## 2. Use Cases Plan

Use `UC-find-the-right-documents` steps 3–5 to check that an agent can follow references to the relevant
source passage. Keep the human flow in `UC-read-formal-document` and its screens unchanged.

## 3. Architecture & Decision Impact

Describe the optional embedded repository in `ARCH-05-2-components`. Keep the CLI behind the documents
use case and reuse existing dependency directions. Planning should record the engine trade-off if adopted.

## 4. Development Conventions & Governance

Document schema discovery, the default review summary, citation expansion and raw Cypher in
`docs/development/reference/docs.md`. Specify parameter binding, stable summary order, JSON, budget errors,
missing engine guidance and exit codes under `ARCH-08-1-agent-output`.

## 5. System Before & After Comparison

An agent chains grouped one-hop lookups today. A path summary would distinguish two mentions of one
rule from citations of two different rules. Sum the counts for each document pair and check them against
`CAP-DOCS-document-lookup` §3.3. Compare decision replacements separately against §3.3a.

## 6. Formal Responsibility Impact and Maintenance

- **Domain.** The document model owns identity. Exercise an alias, two mentions and a missing target.
- **Design.** The repository maps parsed citations to engine rows. Test a fresh build from the same input.
  The engine file has no interchange contract.
- **Operations.** A missing extra has one CLI remedy in the reference. No daemon or incident runbook is needed.
