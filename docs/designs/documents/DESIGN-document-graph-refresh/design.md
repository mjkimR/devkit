---
id: DESIGN-document-graph-refresh
title: "Reusing citations across Git snapshots"
status: active
summary: "How graph changes captures two inputs, reprojects affected citations and verifies a disposable HEAD baseline."
area: documents
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-document-lookup]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_cache.py
  - packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_inputs.py
  - packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph_projection.py
  - packages/devkit-docs/src/devkit_docs/features/documents/services/graph_changes.py
---

# [DESIGN-document-graph-refresh] Reusing citations across Git snapshots

A change to an alias or a rule can break citations in files Git reports as untouched.
`GraphChangesUseCase` retains the evidence for each occurrence so a reviewer can open a group
and locate both versions. `ADR-document-graph-refresh` explains the choice of a single HEAD baseline.

## Capturing a pair

Read HEAD once per capture. Read regular blobs from the pinned tree and, for a staged comparison,
from the selected commit index. The public `commit_index` selector handles the temporary index
passed through by a hook. Stage-zero entries provide object IDs for batch reads. Comparing the
change statuses and paths under the two Git views of intent-to-add distinguishes those entries
from real empty blobs, even for a previously tracked path. Working comparisons
walk the roots strictly, including eligible untracked files. A second capture checks both identities
and texts before reporting or saving. A read failure or a change stops the comparison.

An input manifest includes the eligible files under `docs/` and `specs/` and the regular file
`.devkit/config.toml` when present. Order by the list of directory components, then filename.
This visits the files of each directory before its children. Start a SHA-256 digest with the UTF-8
commit ID, `unborn`, `index` or `working`. For each file append NUL, UTF-8 relative POSIX path,
NUL and the 32 raw bytes of SHA-256 over file bytes. The lowercase hex result is the identity.
Decode text as UTF-8 with universal newlines for both indexing and replacement statements.

## Selecting source files

Construct both indexes through supplied readers. Derive nodes including history and namespace
before applying any view. If settings or derived scope change, project the entire target.
Otherwise take changed text and nodes on either side and collect the old and new IDs and aliases.
Scan full HEAD edges for those written names, even unresolved ones. Include all replacement
sources on any change because a third spelling can determine the matching statement or scope.
Reproject selected and new sources, skipping deleted sources. Keep remaining occurrences together
per source in index order. A check builds both sides again without edge reuse and compares
the full graphs, notices and unpaged transitions.

For example, delete a target rule while leaving the document in place. Its node still has the
same path and ID. The changed text selects the document, references by ID and references by
alias. In the four-source fixture the fourth source cites only a referring document. Its edge
can be reused. The three affected sources and the reused one yield the same evidence as rebuilding four.

## Pairing and reopening evidence

Within one source ID, path, source rule and target fragment, order occurrences by start, end and
occurrence ID. For untouched files match field, span and spelling before comparing derived relations.
For edits, cancel identical evidence, then match equal semantic sides, then equal written names.
Consume matches once in source order. Pair the last two different spellings only if each side has
one unmatched item. Report the rest separately. Group by both semantic sides.

For the handle, hash compact UTF-8 JSON without ASCII escaping, using backslash escapes for
unencodable characters. Start SHA-256 with the object containing `before_id`, `after_id`,
`staged`, `namespace`, `history` in that order. Append each complete occurrence object in order,
without separators. Each object starts with `source`, `source_path`, `source_rule`, `fragment`, then
`before` and `after`. Each present side uses `relation`, `written`, `target`, `target_path`, `reason`,
`rule_error`, `scope`, `proposed`, `statement`, then `occurrence`, `field`, `line`, `column`, `start`,
`end` and `statement_line` in order. Missing values are JSON null. The lowercase hex digest binds
the full evidence regardless of page size.

## Baseline datasheet

The single generation at `.devkit/transient/docs/document-graph.json` uses the safe memo directory
checks. Both the directory and file must be ignored. Write a temporary sibling, then atomically
replace the file. Each reader opens one generation. Invalid storage or a failed write leaves
in-memory comparison available.

The format is compact ASCII-escaped JSON with sorted object keys. `checksum` is lowercase SHA-256
hex over that encoding of `payload`. The payload contains the following fields.

- `key` holds schema number 1, the extractor fingerprint from the parse memo (including graph
  repositories), SHA-256 hex of the resolved worktree path in filesystem bytes, and the HEAD
  manifest identity. The reader recomputes the key from its own checkout.
- `nodes` lists full graph nodes in path order with `id`, `path`, `history`, `namespace` and `status`.
  The caller checks them against its newly derived HEAD nodes.
- `edges` lists occurrences by source path. Within a source, take indexed references in the order
  supplied by the index, then ADR and PADR `supersedes` entries in declaration order.
  This determines the zero-based occurrence ordinal before pairing sorts by span.
  Each edge stores source path, target path or unresolved
  object (`written`, `reason`), relation and every relationship property from `docs graph schema`.
  The reader validates types, endpoints and uniqueness before reuse.

An empty generation with digest and fingerprint values abbreviated looks like this.

```json
{"checksum":"…","payload":{"edges":[],"key":{"extractor":"…","identity":"…","schema":1,"worktree":"…"},"nodes":[]}}
```

## Authority boundary

`CAP-DOCS-document-model#graph-snapshot-equivalence` and `CAP-DOCS-document-model#graph-publication`
own reuse and publication. `CAP-DOCS-document-lookup` §3.10 owns comparison, grouping, ordering
and verification. The saved file is disposable and has no authority over document identity.

## Update triggers

Recheck this design when `GraphChangesUseCase`, the manifest, graph schema, fingerprint, pairing,
handle fields or publication changes. Replay the example and interruption checks with
`uv run pytest packages/devkit-docs/tests/integration/features/documents/test_graph_reuse.py packages/devkit-docs/tests/integration/features/documents/test_graph_cache.py`.
