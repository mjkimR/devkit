---
id: PROP-document-graph-query
title: Query document relationships with read-only Cypher
summary: "Let agents trace bounded paths between documents and inspect the Markdown citations behind each result."
status: reviewing
created_at: 2026-12-22
target_area: capabilities/documents/
priority: high
size: L
planning_effort: medium
dev_effort: medium
milestone: MS-document-graph
boundaries:
  owns:
    - docs/capabilities/documents/
    - docs/development/reference/docs.md
    - packages/devkit-docs/
    - uv.lock
    - docs/architecture/
    - docs/decisions/
  excludes:
    - scripts/affected_tests.py
    - extensions/devkit-viewer/
    - packages/devkit-agt/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-document-graph-query] Query document relationships with read-only Cypher

## 1. Background & Hypothesis

If the meaning of `CAP-DOCS-document-model#outcome-traces` changes, which documents should an agent open
first? `CAP-DOCS-document-lookup` §3.3 groups a single hop by partner.
The index retains the individual citations (`packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py:402`).
The viewer resolves incoming links separately (`extensions/devkit-viewer/frontend/src/features/document/references.ts:127`).

A discoverable schema and bounded read-only Cypher should give the agent enough context to choose what
to read next and explain why. Reuse the engine findings in `MAT-document-graph-engines`.

## 2. Technical Spike Questions

- **Q1.** Can an agent discover the schema, follow two hops and explain which passages merit review?
- **Q2.** Can GraphQLite run as an optional dependency on Linux and macOS with Python 3.12?
  Check runtime SQLite compatibility, read-only enforcement, cancellation and result limits with small fixtures.
- **Q3.** Which shared representation preserves grouped counts, ambiguous aliases and dangling references
  across CLI and viewer fixtures?

## 3. Proposed Design & Impact

### What earns a relationship type?

Use a separate type when the source declares a distinction that changes how an agent follows a link.
For example, `REFERENCES` locates a citation and `SUPERSEDES` identifies a replacement decision.
Only an explicit prerequisite declaration establishes a dependency. Keep each citation's field, spelling,
location and any source and target rule IDs. Resolve aliases through `CAP-DOCS-document-model` and preserve the reason
for any unresolved target. Allow explicit history and namespace filters.

### What should the agent see first?

Show each directed relationship with document IDs and any rule fragments at both ends. Count repeated
mentions together only when the source, relation and target match, including both rule fragments.
Preserve distinct paths. Show the reason for an unresolved destination. Let the agent expand a hop to
inspect every written ID, field and source location.

These two rows from the proposed summary show how the viewer connects to the rule.

| Source | Relation | Target | Mentions |
| --- | --- | --- | ---: |
| `CAP-DOCS-document-lookup#related-decisions` | `REFERENCES` | `CAP-DOCS-document-model#outcome-traces` | 1 |
| `CAP-VIEW-repository-viewer#area-rollup-endpoint` | `REFERENCES` | `CAP-DOCS-document-lookup` | 1 |

The lookup counts decision traces in an area rollup. The viewer exposes that rollup.
The viewer's direct citations of the model do not name the rule in question.
Inspect the two source passages at `4f301b480` (body lines 272 and 226, respectively).
Recheck document totals with `devkit docs refs` on each target using `--direction in`.

### How does Cypher expose the same facts?

Start with GraphQLite 1.0.0 behind a repository in the existing documents feature. Build from Markdown on
demand. Let agents inspect the schema and run parameterized read-only Cypher through a use case.
Raw queries return the requested columns and preserve row multiplicity unless the query groups them.
This example binds `$id` to `CAP-DOCS-document-model` and `$rule` to `outcome-traces`.

```cypher
MATCH (d:Document)-[r:REFERENCES]->(:Document {id: $id})
WHERE r.fragment = $rule
OPTIONAL MATCH (other:Document)-[:REFERENCES]->(d)
RETURN DISTINCT d.id AS direct, other.id AS indirect
ORDER BY direct, indirect
LIMIT 50
```

Return bounded results with stable identifiers and a way to retrieve each source location. Enforce read-only
access at the storage boundary. Restrict external I/O and bound work separately from the row limit.
Compare duplicate, cyclic, ambiguous, archived and missing references against existing lookups. Keep
`docs refs`, `docs show` and rules usable when the optional engine is absent.

**Scope excluded.** No GraphQL, service, viewer rewrite, Git refresh, or source analysis. Code links end at
declared paths and evidence from `CAP-DOCS-contract-evidence`. Reuse existing feature dependencies only.

## 4. Lifecycle & Retirement Criteria

Walk through the opening question once. Ask the agent what it would read next and why. In the existing
review, check the cited passages and give two informal scores from 1 (misleading) to 5 (clear and useful).

- **Fidelity.** Can the reviewer recover each citation and distinguish a rule reference, a document mention
  and an explicit dependency?
- **Clarity.** Can the reviewer choose the next document from the summary without sifting through duplicate
  rows or opening every detail?

Give one verdict on whether the agent has enough context to start. If a detail is missing or distracting,
cite one example and suggest a correction. The scores carry no threshold. Stop after this walkthrough
without a separate report, repeated runs or performance measurements.

Keep correctness checks separate. Use fixtures to verify citation locations, compatibility with existing
lookups and rejection of writes on both platforms. Disabling the optional query interface must leave all
Markdown and ordinary lookup commands usable.
