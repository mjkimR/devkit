---
id: SPEC-document-graph-query
title: Query document relationships with read-only Cypher
summary: Let agents trace bounded paths between documents and inspect the Markdown citations behind each result.
status: planned
created: 2026-12-22
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-document-graph-query] Query document relationships with read-only Cypher

## 1. Problem Statement & Motivation

Handed off from proposal PROP-document-graph-query on 2026-12-22.
- **Preserved Materials**: `docs/materials/2026-12/20261222-document-graph-query`
- Target Docs Blueprint: `PROP-document-graph-query-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

If the meaning of `CAP-DOCS-document-model#outcome-traces` changes, which documents should an agent open
first? `CAP-DOCS-document-lookup` §3.3 groups a single hop by partner.
The index retains the individual citations (`packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py:402`).
The viewer resolves incoming links separately (`extensions/devkit-viewer/frontend/src/features/document/references.ts:127`).

A discoverable schema and bounded read-only Cypher should give the agent enough context to choose what
to read next and explain why. Reuse the engine findings in `MAT-document-graph-engines`.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Query document relationships with read-only Cypher so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

- **Q1.** Can an agent discover the schema, follow two hops and explain which passages merit review?
- **Q2.** Can GraphQLite run as an optional dependency on Linux and macOS with Python 3.12?
  Check runtime SQLite compatibility, read-only enforcement, cancellation and result limits with small fixtures.
- **Q3.** Which shared representation preserves grouped counts, ambiguous aliases and dangling references
  across CLI and viewer fixtures?

### 3. Proposed Design & Impact

#### What earns a relationship type?

Use a separate type when the source declares a distinction that changes how an agent follows a link.
For example, `REFERENCES` locates a citation and `SUPERSEDES` identifies a replacement decision.
Only an explicit prerequisite declaration establishes a dependency. Keep each citation's field, spelling,
location and any source and target rule IDs. Resolve aliases through `CAP-DOCS-document-model` and preserve the reason
for any unresolved target. Allow explicit history and namespace filters.

#### What should the agent see first?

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
Inspect the two source passages at `ff8233f60` (body lines 272 and 226, respectively).
Recheck document totals with `devkit docs refs` on each target using `--direction in`.

#### How does Cypher expose the same facts?

Build from Markdown on demand in the existing documents feature. A use case exposes schema
discovery and parameterized read-only Cypher.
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

For document-level exploration, ask which documents cite a given document within three hops.
The upper bound limits depth. It does not cap the number of matches.

```cypher
MATCH (d:Document)-[:REFERENCES*1..3]->(:Document {id: $id})
RETURN DISTINCT d.id AS source
ORDER BY source
LIMIT 50
```

#### Planning decisions

**Q1. Follow citations in either direction.** Start with `devkit docs graph schema`. Show a copyable
query with its parameter object, the Cypher subset, labels, properties, directions, filters and limits.
For the opening question use
`devkit docs graph paths CAP-DOCS-document-model#outcome-traces --direction in --depth 2`.
A rule seed restricts the first hop as in `docs refs`. Subsequent hops join by document.
The second row above concerns the lookup document. It does not prove the viewer cites that rule.

Keep arrows in authored direction. Order paths by hop count then by the sequence of directed grouping keys.
Emit each grouped hop once with a handle. Show paths as handle sequences. End a path after showing a
return to an already visited document. Keep other paths to that document. Page
`devkit docs graph detail HANDLE` by location until every occurrence can be inspected.
Use a fixed-size handle bound to the selected view, grouping key and ordered evidence.
If one citation cannot fit, mark omitted text and give its workspace-relative path, field,
line, column and character span. Reserve space for one such locator. Advance by that occurrence.
Test an oversized fragment followed by a normal one and reconstruct both from Markdown. Refuse changed evidence
and suggest repeating the traversal. Never reuse engine row numbers.

**Q2. Keep the engine replaceable.** Evaluate GraphQLite 1.0.0 as a lazy `devkit-docs[graph]`
extra. The macOS trial in `MAT-document-graph-engines` supports a first candidate only.
Before enabling queries, Development must demonstrate wheel loading with SQLite 3.45 or newer
on Python 3.12 on Linux and macOS. Exercise ordinary commands in a fresh no-extra install.
Check duplicate, cyclic and multi-hop examples with distinct occurrence IDs, typed parameters,
optional matches, nulls and explicit ordering. If either platform or the safeguards below fail,
stop adoption and report the failing fixture. Do not silently switch languages or relax limits.

Expose `devkit docs graph query` with the Cypher statement and a bound JSON parameter object.
Accept one parsed statement from the published read subset. Include fixed-length MATCH chains,
bounded directed patterns such as `[:REFERENCES*1..3]`,
OPTIONAL MATCH, WHERE equality, named parameters, scalar property projections, DISTINCT, ORDER BY
and LIMIT for the example above. Require positive literal bounds and reject open-ended,
reversed or excessive ranges before execution. Check the sum of maximum hops across all patterns
against the published ceiling. Test the three-hop fixture in `MAT-document-graph-engines` and
a chain with a fourth hop that must stay out of the result. Reject unknown syntax, procedures, extension loading,
file or network access, mutation and multiple statements before execution. Never interpolate parameters.
Build privately, close the writer and query through read-only storage. Bound pattern length, input,
elapsed execution and output independently. Publish finite defaults and hard maxima in the schema.
Cancel and release the reader on timeout or interruption. Verify an unchanged source and database
after rejected writes and no side effect from refused I/O. Verify cancellation even for a query
with a small result and large intermediate work. A budget failure yields an error without partial rows.
Detect output overflow with an extra row or a byte check and mark truncation at a complete record.

**Q3. Preserve occurrence identity.** Project the index once per invocation as
`ADR-document-graph-projection` describes. `Document` nodes carry ID, path, status, history and
namespace. Resolve repository-wide before filtering. Start with current documents in all namespaces.
Allow explicit namespace selection and `--history`. A filtered document is absent from the selected
graph, never a missing target. For parity with `docs refs`, include history and all namespaces.

An edge carries the field, written ID, 1-based line and column, source rule from its extent,
target fragment as written (`fragment`) and resolution. Keep physical source paths distinct
when IDs collide. A missing or ambiguous document ends at an `Unresolved` node keyed by spelling
and reason. A bad or ambiguous fragment still counts toward its unique document, with a separate
rule error. Never infer a resolved rule from that edge.

Map a valid `depends_on` entry on a milestone or Unit anchor to `DEPENDS_ON` once. Other indexed
mentions use `REFERENCES`. Keep decision `SUPERSEDES` separate with whole or partial scope and the
optional source statement from `docs refs --supersedes`. Distinguish proposed replacements
by PADR source in both directions. For parity, compare each outgoing entry but only ADR sources
once each on incoming lookup. Exclude Unit provenance. An alias names
a document and adds no edge. Compare with existing viewer examples only where reference semantics
coincide. The viewer keeps its current resolver and screens.

**Planning comparison.** Joining existing grouped rows is cheaper but loses repeated locations.
A separate parser duplicates alias and exclusion decisions. The selected projection keeps one
owner and serves both summaries and direct queries. Recovering every citation decides the tradeoff.

**Scope excluded.** No GraphQL, service, viewer rewrite, Git refresh, or source analysis. Code links end at
declared paths and evidence from `CAP-DOCS-contract-evidence`. Reuse existing feature dependencies only.

### 4. Lifecycle & Retirement Criteria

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

