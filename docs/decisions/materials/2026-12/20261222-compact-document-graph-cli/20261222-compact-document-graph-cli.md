---
id: MAT-compact-document-graph-cli
title: Path totals, hop grouping and view-independent handles
created_at: 2026-12-22
---

# [MAT-compact-document-graph-cli] Path totals, hop grouping and view-independent handles

Evidence at `ff776e200` on this repository's documents, macOS 15 on arm64. Paths under the documents feature are
relative to `packages/devkit-docs/src/devkit_docs/features/documents/`. `MAT-graph-cli-code-sweep` holds the timings of
the saved baseline and the output samples.

| Question | Observation | Consequence |
| --- | --- | --- |
| Q1 | The largest traversal tried has 184,425 paths (`CAP-DOCS-document-model`, incoming, history, depth 3). Walking all of them took 179 ms. Depth 1 took at most 62 ms. | Count every path. Give an exact total at each depth. |
| Q2 | Joining the target fragments of one document pair turns 86 first-hop paths of `CAP-DOCS-document-lookup` into 49, and 2,006 second-hop paths into 1,030. | Group a hop by document pair. A page then covers about twice as much. |
| Q3 | Each of 3,125 hops of the current view has the same occurrences in the full view. The same holds for the 2,622 hops grouped by pair and for the 32 routes of both matrices. | A hop or route handle needs no view. A change group does, because a filtered endpoint removes one side. |
| Q4 | See the retained behavior below. | Move those assertions to the default command. |

## Why hop evidence ignores the view

A view filters documents, not citations. Every citation of a hop shares both endpoints, so a view shows all of them or
none (`usecases/graph.py:102-117`, `repositories/graph_projection.py:87-103`). A matrix route key holds the source, step
owners, destination and capabilities (`services/matrix.py`), so its rows also appear together.

The repository registers no package namespace. The namespace half of this result rests on the reading above and needs a
fixture with two namespaces in Development.

## Text size

The estimate keeps 16-character handles, one line per pair, the shared target on one line and one physical path per
source.

| Seed, incoming | Hops now | Hops by pair | Text now | Estimate |
| --- | ---: | ---: | ---: | ---: |
| `CAP-DOCS-document-lookup`, current | 85 | 49 | 19,857 B | 9,253 B |
| `CAP-DOCS-document-model`, current | 148 | 103 | not measured | 18,371 B |

## Behavior to retain from the removed tests

- A comparison reads only its captured inputs, including a temporary commit index
  (`tests/e2e/features/documents/test_graph_changes.py:91-107`).
- An input that changes during capture exits 2 with `DOCS_GRAPH_CHANGED`, and an unreadable input exits 2 with
  `DOCS_GRAPH_SNAPSHOT` (`:184-198`, driven through `--refresh` today).
- A comparison writes no file (`:70`, `:86`, `:181`, `:198`).
- A changed alias or rule affects citations in untouched sources
  (`tests/integration/features/documents/test_graph_reuse.py`, through incremental reuse today).

Tests of the cache format, storage safety, publication and incremental equivalence end with the code they test:
`test_graph_cache.py` and the reuse assertions of `test_graph_reuse.py` and `test_content_refresh.py`.
