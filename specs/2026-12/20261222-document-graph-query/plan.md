---
id: PLAN-document-graph-query
spec: SPEC-document-graph-query
---

# Technical plan for `SPEC-document-graph-query`

## 1. Constitution & Invariant Review

`ADR-document-graph-projection` authorizes the namespace clarification in
`CAP-DOCS-document-lookup#namespaces-ignored-for-identity`. No further conflict.
At 909067eb the index still exposes location-bearing references and ordinary refs still groups them.
`ARCH-08-1-agent-output`, `CAP-ADV-agent-advisory-protocol` and `CAP-CLI-agent-cli-toolkit`
apply to the CLI. No screens change.

## 2. Architecture Overview & Impact

- Domain (US-1, AC-01–02). `CAP-DOCS-document-model` owns the edge meaning and identity.
  Project DocumentIndex canonical IDs before selection, including ambiguous aliases as unresolved.
  Mirror the ordinary supersession use case and verify full partner totals.
- Design (US-1, AC-03–04). Add graph operations under documents in `ARCH-05-2-components`.
  Keep grouped traversal independent of the engine to preserve all source evidence.
  Rebuild and compare ordered evidence for stable handles.
- Operations (US-2, AC-05–06). `ARCH-05-1-containers` records the lazy devkit-docs[graph] extra,
  `CAP-HARN-command-mount` the command and `CAP-DOCS-document-lookup` failures, ordering and limits.
  Keep syntax and remedies in the docs reference and package README. Test startup with and without the extra.
  No daemon, new feature edge, migration or durable format.
- GraphQLite 1.0.0 loaded on CPython 3.12.8 with SQLite 3.47.1 on macOS and on CPython 3.12.16
  with SQLite 3.46.1 on Linux arm64 (Host trial including read-only refusal). Require SQLite 3.45+.
  The orchestrator generates uv.lock after T-02. The extra is enabled for workspace tests only by default.

## 3. Component & Interface Design

```text
docs graph → documents use case → repository projection → grouped path service
                              ↘ parsed query → isolated GraphQLite reader
```

```text
docs graph schema
docs graph paths ID [--direction in|out] [--depth 1..3]
docs graph detail HANDLE [--offset N]
docs graph query STATEMENT [--params JSON]
```

Common data flags are --namespace (selected plus global), --history and --limit (50 by default,
500 maximum). All commands accept --format text|json and -w. A successful JSON payload carries schema
facts, hops and paths as handle sequences, occurrences with next offset, or columns and rows.
Return truncated for omitted results. Cap data at 65536 UTF-8 bytes. Reserve space for locators.

T-01 publishes immutable records in models.graph. Use the following functions in Wave 2.
All payloads are dict[str, Any]. Surface validation via ArgumentError and engine failures via advisory errors.

```python
# repositories.graph
project(index: DocumentIndex, view: View) -> Graph
# services.graph (resolve seed alias/rule via index in use case, supply canonical seed)
paths(graph: Graph, seed: str, direction: str, depth: int, limit: int) -> dict[str, Any]
detail(graph: Graph, handle: str, offset: int, limit: int) -> dict[str, Any]
# services.cypher
parse(statement: str, params: str, limit: int) -> Query
# repositories.cypher
execute(graph: Graph, query: Query) -> dict[str, Any]
```

Accept one fully consumed MATCH with directed fixed or bounded typed edges, OPTIONAL MATCH,
equality to bound scalar parameters, scalar property RETURN with aliases, DISTINCT, ORDER BY and LIMIT.
Support both examples in `SPEC-document-graph-query` at 909067eb. Validate positive literal bounds
and sum all maxima across clauses. Limit statement and JSON input to 8192 UTF-8 bytes each.
Use a single three-hop ceiling across patterns. Return one extra row internally to detect truncation.

## 4. Storage & State Management

Use source path for physical document identity and spelling and reason for unresolved nodes.
Use stable per-occurrence IDs. Group by directed endpoints including paths, fragments and relation.
Hash ordered evidence, view and key for a fixed-size handle. Keep statements and proposal status on
replacement edges. Build privately and query through a separate read-only connection.

## 5. Error Handling & Edge Cases

Terminate and reap isolated work after 10 seconds or on interrupt. Reject unsafe or unrecognized
syntax before dispatch and pass parameters as data. Return 2 with remediation on invalid input,
stale handles, unavailable engine or budget failure and 0 for success including marked truncation.

## 6. Verification & Test Plan

Run each task exit and the wave checks, then committed rules against 7c0a004bd3778ba02e9ef5a41ffdbdac5f81b02f.
Compare the same history-enabled fixture with ordinary refs as the graph-disabled baseline.
Exercise `MAT-document-graph-engines` cycles, duplicates, a fourth hop, optional nulls, typed values,
ordering, refusal with unchanged files, interruption and timeout even for tiny outputs.
Test ordinary lookup in a clean environment without the extra. Ask the independent reviewer once
to trace `CAP-DOCS-document-model#outcome-traces` two hops incoming, check the passages and
score fidelity and clarity from 1 to 5 with one verdict and brief critique. No score threshold.
