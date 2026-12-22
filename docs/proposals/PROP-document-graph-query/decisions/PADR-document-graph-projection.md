---
id: PADR-document-graph-projection
title: Project indexed citations into a disposable graph
summary: For multi-hop document review, we project indexed occurrences into a disposable embedded graph to keep Cypher results traceable to Markdown, accepting a rebuild for each invocation.
proposal: PROP-document-graph-query
# supersedes: [ADR-<slug>]   # write Supersedes in part `ADR-<slug>`: <the replaced clauses>. in Decision Outcome
status: draft
created_at: 2026-12-22
---

# [PADR-document-graph-projection] Project indexed citations into a disposable graph

## 1. Context & Problem Statement

An agent can follow a reference with `devkit docs refs`. If it joins two such listings by document
ID, it loses which rule, field or repeated mention justified each hop. A second parser could attach
those details, but it would also have to reproduce the alias and exclusion rules in
`CAP-DOCS-document-model` §§3.3–3.5.

## 2. Decision Drivers

- Explain each path with the exact passages a reviewer can open.
- Keep reference resolution consistent with ordinary lookups as documents change.
- Let an agent ask its own bounded Cypher questions while keeping ordinary installs independent of the engine.

## 3. Considered Options

- **Join existing summaries** needs little code but cannot recover separate citations from counts.
- **Parse Markdown for a standalone graph** can expose occurrence edges directly but would maintain
  two sets of decisions about references and aliases.
- **Project indexed occurrences into an optional embedded graph** (selected) adds a projection and
  query checks. It keeps a single resolver and makes the database disposable.

## 4. Decision Outcome

Use an on-demand projection of the document index. Group its edges for review and expose individual
edges to read-only Cypher. This keeps joins possible without losing source evidence.

- Markdown remains authoritative and a clean projection uses the document index for identity.
  → `CAP-DOCS-document-model` the **Graph projection** draft (MUST).
- Every grouped hop can be expanded to its source citations.
  → `CAP-DOCS-document-lookup` the **Citation detail** draft (MUST).
- The query interface admits a bounded read-only subset of Cypher.
  → `CAP-DOCS-document-lookup` the **Read-only query** draft (MUST).
- Ordinary lookups work independently of the graph dependency.
  → `CAP-DOCS-document-lookup` the **Optional engine** draft (MUST).
- Graph namespace filters select a view after repository-wide resolution.
  → `CAP-DOCS-document-lookup` the **Namespace filtering after resolution** draft (MUST).

## 5. Consequences

- A replacement engine can rebuild from Markdown. It has to pass the same query and evidence fixtures.
- Rebuilding costs work on each invocation. A retained index would need an explicit freshness contract.
- Evaluate GraphQLite first using the duplicate-edge and read-only cases in `MAT-document-graph-engines`.
  An engine failing the platform or isolation checks cannot ship under this decision.

## 6. Confirmation

Compare one-hop totals and replacement statements with both modes of `docs refs`.
Check duplicate occurrences, failed queries, bounded execution and an installation without the extra.
