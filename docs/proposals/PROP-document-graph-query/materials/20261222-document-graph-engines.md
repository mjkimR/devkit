---
id: MAT-document-graph-engines
title: Embedded Cypher engines for document traversal
summary: "A local trial compared path results, duplicate citations, read-only access and refresh visibility across three embedded engines."
created_at: 2026-12-22
---

# [MAT-document-graph-engines] Embedded Cypher engines for document traversal

GraphQLite is the first candidate for a disposable local index. Its reader observed an external commit
without reopening the database. Its SQLite version requirement and concentration of maintenance need
verification before adoption. This trial does not establish production readiness.

## Maintenance signals

The GitHub repository API returned these counts on 2026-12-22 in Korea. The author sample covers the
first page of up to 100 commits since 2026-09-22, grouped by login or author name. It measures activity
in that sample. Stars measure interest. Neither measure establishes correctness.

| Repository API | Release tested | Stars | Forks | Authors in sample |
| --- | --- | ---: | ---: | ---: |
| [GraphQLite](https://api.github.com/repos/colliery-io/graphqlite) | [1.0.0](https://pypi.org/project/graphqlite/1.0.0/) | 550 | 37 | 1 across 100 commits |
| [GraphDBLite](https://api.github.com/repos/ds7n/graphdblite) | [0.3.1](https://pypi.org/project/graphdblite/0.3.1/) | 3 | 1 | 1 across 14 commits |
| [LadybugDB](https://api.github.com/repos/LadybugDB/ladybug) | [0.24.0](https://pypi.org/project/ladybug/0.24.0/) | 2,035 | 187 | 4 across 100 commits |

GraphQLite [requires SQLite 3.45 or later](https://colliery-io.github.io/graphqlite/how-to/installation/).
Its [1.0.0 release](https://github.com/colliery-io/graphqlite/releases/tag/v1.0.0) fixes multi-hop query
results and a double free. Include those cases in upgrade checks. GraphDBLite identifies its release as
alpha on PyPI. LadybugDB has the broadest sample of contributors and a documented
[restriction on concurrent database objects](https://docs.ladybugdb.com/concurrency/).

## Reproduction

The trial ran isolated wheels on macOS 15.7 arm64, CPython 3.12.8 and SQLite 3.47.1. Create five
`Doc` nodes named A through E. Add two `REF` edges from A to B and one each from B to C, C to A,
C to D and E to A. Add an `OTHER` edge from A to E. LadybugDB needs node and relationship tables first.

```cypher
MATCH p = (a:Doc {name:'A'})-[:REF*1..3]->(b:Doc)
RETURN b.name AS nm, length(p) AS hops
```

All engines returned two copies of each pair (B, 1), (C, 2), (A, 3) and (D, 3). Reopening the files in
another process gave the same result. GraphQLite preserved both edges with Cypher `CREATE`. Its Python
`upsert_edge` merged the two when their IDs were absent or equal. Distinct `edge_id` values preserved both.

Each read-only test rejected `CREATE` and left five nodes. In a separate test, finish the read transaction,
keep the reader open and commit a sixth node from another process. Repeat the count before and after reopening.

| Reader | After external commit | After reopening |
| --- | ---: | ---: |
| GraphQLite SQLite URI `mode=ro` | 6 | 6 |
| GraphDBLite `begin_read()` for each query | 6 | 6 |
| LadybugDB `read_only=True` | 5 | 6 |

GraphQLite also rejected a write with `PRAGMA query_only=ON` tested separately. LadybugDB retained the
old count even with a fresh connection on the same database object. This sequence exceeds its documented
concurrency guarantees. Do not rely on the observed writer success.

## Remaining checks

Repeat on Linux and on the full repository. Compare graph answers against direct document lookup.
Exercise interrupted refresh, multiple worktrees, a held read transaction, simultaneous writers and costly
paths. The write rejection above covers one statement. Test the allowed query surface for external I/O,
resource limits and mutation before exposing it to an agent.
