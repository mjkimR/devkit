---
id: MAT-document-graph-refresh
title: Inputs and reuse boundaries for citation changes
created_at: 2026-12-22
---

# [MAT-document-graph-refresh] Inputs and reuse boundaries for citation changes

Evidence at `f36baa50c`. Paths under the documents feature are relative to
`packages/devkit-docs/src/devkit_docs/features/documents/`.

| Question | Source and observation | Consequence |
| --- | --- | --- |
| Q1 | `repositories/index.py:214–266` reads supplied paths and text, sorts documents and derives bundle history. `services/namespaces.py:93–108` consults the anchor. | Compare full manifests including membership and derived node state. Git status or timestamps alone miss changes. |
| Q2 | `repositories/index.py:303–318` gives declared IDs precedence. `repositories/graph.py:51–85,97–144` also resolves statement IDs and reverse replacement metadata. | Scan baseline edges by written name including unresolved names. Recompute decision replacements conservatively. A second persistent reverse index would duplicate the edge set. |
| Q3 | `usecases/graph.py:89–104` loads config from disk. `repositories/graph.py:59` reopens the decision. | Pass captured text and settings to the shared projector. Merely supplying an index reader leaks working bytes. |

### Staged alternatives

The scout traced `CAP-GATE-commit-gates` and the snapshot helper at
`packages/devkit-agt/src/devkit_agt/features/rules/repositories/workspace/snapshot.py:64–80,125–140,177–194`.
A staged rule can reuse materialization but its in-place path can see untracked files. Its
`write-tree` step is unnecessary for reading a list of blobs. A changed-file rule would also need
to expand scope to unchanged sources. Use the public commit-index selector with an explicit
stage-zero blob reader in documents. This keeps temporary commit indexes and existing gate policy
without a gate import of the document feature. Verify through a real temporary-index hook fixture.

### Baseline and clean comparison

Keep a single file under `.devkit/transient/docs/` only where safe and ignored. Validate its format,
payload checksum, worktree identity, HEAD tree, sorted path and content digests, schema, extractor
and settings before reuse. On a miss reproject HEAD. Write a complete sibling and atomically
replace the generation. Readers open one generation and revalidate against their own captures.
Concurrent writers can waste work without merging generations.

`devkit docs graph paths ADR-bare-planned-markers --history --format json` reported one group
of three references to `CAP-DOCS-document-model`. Expanding its handle with `graph detail`
gave body positions 69:31, 72:5 and 75:5. The staged deletion comparison in
`SPEC-document-graph-refresh` remains a Development fixture.
Use a full projection of each same captured input as the oracle. Include moved citations,
partial staging, filtered endpoints and aliases that start or stop resolving. Compare exact
evidence before truncation. No timing comparison is needed.

### Independent challenge

- `repositories/index.py:156–178` silently skips directory errors and hidden names.
  The supplied file-list filter at lines 229–236 permits hidden basenames. Strict comparison
  capture needs a common membership test on all sides. A clean projection of an incomplete
  manifest cannot detect the omission.
- `repositories/graph.py:88–112` derives the relation using the resolved document.
  In `packages/devkit-docs/tests/integration/features/documents/test_graph_projection.py:98–107`
  a prerequisite spelling points at an auxiliary file. Its deletion changes both relation and
  resolution. Matching by the original span first preserves this loss as one review item.
