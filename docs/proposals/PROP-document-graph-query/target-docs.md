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

Draft additions to `CAP-DOCS-document-model` §3.3:

1. **Graph citation identity**: WHEN projecting a citation, the document graph MUST retain its source ID, field, source location, written target and optional rule fragment.
2. **Graph target resolution**: IF a written target has no unique resolution, THEN the graph MUST preserve the unresolved reason without choosing a destination.
3. **Graph relation meaning**: The graph MUST distinguish ordinary citations from decision supersession.

Draft additions to `CAP-DOCS-document-lookup`:

1. **Graph discovery**: WHEN asked for the graph schema, the CLI MUST report the supported labels, relationship types, properties and query limits.
2. **Read-only query**: IF a query requests mutation or external I/O, THEN the query interface MUST reject it before any side effect.
3. **Bounded traversal**: WHEN a graph result exceeds the output limit, the CLI MUST mark the result as truncated.
4. **Optional engine**: IF the graph engine is absent, THEN existing document lookup commands MUST remain usable.

## 2. Use Cases Plan

The agent traces incoming paths and inspects a citation. Compare against the same Markdown selected for
`UC-read-formal-document`. Its human flow and screens remain unchanged.

## 3. Architecture & Decision Impact

Describe the optional embedded repository in `ARCH-05-2-components`. Keep the CLI behind the documents
use case and reuse existing dependency directions. Planning should record the engine trade-off if adopted.

## 4. Development Conventions & Governance

Draft schema discovery and query syntax in `docs/development/reference/docs.md`. Specify parameter binding,
deterministic ordering, JSON, budget errors, missing engine guidance and exit codes under `ARCH-08-1-agent-output`.

## 5. System Before & After Comparison

An agent chains grouped one-hop lookups today. A path query would return ordered hops with inspectable
citations. Check grouped parity against `CAP-DOCS-document-lookup` §3.3 and §3.3a.

## 6. Formal Responsibility Impact and Maintenance

- **Domain.** The document model owns identity. Exercise an alias, two mentions and a missing target.
- **Design.** The repository maps parsed citations to engine rows. Test a fresh build from the same input.
  The engine file has no interchange contract.
- **Operations.** A missing extra has one CLI remedy in the reference. No daemon or incident runbook is needed.
