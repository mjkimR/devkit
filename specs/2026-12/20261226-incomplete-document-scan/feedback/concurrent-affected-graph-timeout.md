---
id: FB-concurrent-affected-graph-timeout
title: Graph query tests time out during overlapping affected suites
scope: repo
kind: friction
category: other
target: scripts/module.sh
origin: agent
severity: workaround
recurring: true
status: resolved
created_at: 2026-12-26
---

# [FB-concurrent-affected-graph-timeout] Graph query tests time out during overlapping affected suites

## 1. Friction

The same machine ran two affected suites in separate worktrees. Independent graph queries exceeded
the ten-second worker deadline.

- **Context**. Both workers ran `just test-affected` with the default xdist settings.
- **Expectation**. Each suite can execute the graph examples under the production deadline.
- **Actual**. Five tests failed on c34dccd92, including the three-hop graph example with
  `DOCS_GRAPH_TIMEOUT`. The other worker also reported three graph timeouts.
- **Workaround**. Run the affected modules serially. Coordinate one large suite at a time with
  `just test-affected -- -n 4`.
- **Suggestion**. Document the worker-count override for concurrent worktrees in the verification guide.
  A smaller worker count can lengthen an isolated run. Preserve test selection and production deadlines.

## Diagnostic Details

- **Reproduction**. The overlap occurred during Development. Its exact resource threshold is unknown.
- **Expected / Actual**. A bounded three-hop example timed out before returning its expected rows.
- **Versions**. c34dccd92 and base bd047f727.
- **Conditions**. Each default command permits up to eight workers on the shared host.
- **Workarounds Attempted**. All 41 tests in the four affected modules passed serially.
  The coordinated four-worker run passed with the selector's complete affected set.
- **Related Assets**. `scripts/module.sh`, `docs/reference/development/ci-cd.md` and
  `packages/devkit-docs/src/devkit_docs/features/documents/repositories/cypher.py`.

## Evidence

```text
test_graph_engine.py::test_three_hop_incoming_example
Document graph query exceeded 10 seconds.
5 failed, 5679 passed, 1 skipped in 415.29s
Serial run of test_content_engine.py, test_content_matrix.py, test_graph_engine.py and test_read_access.py
41 passed in 49.21s
```

- **Disposition**: In `docs/reference/development/ci-cd.md`, documented running one large suite at a time with `just test-affected -- -n 4`. Selection previews matched with and without the override against `origin/main`. The four-worker run recorded above passed without changing the graph deadline.
