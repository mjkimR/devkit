---
id: DESIGN-starter-origins
title: Comparing project guides with installed starters
status: active
summary: "Explains the two stores of original seed hashes used by offline documentation comparison."
area: documents
related_capabilities: [CAP-DOCS-docs-bundle, CAP-DIST-workspace-ownership, CAP-DIST-sync-and-transactions]
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/usecases/skeleton.py
  - packages/devkit-docs/src/devkit_docs/features/documents/repositories/skeleton.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py
---

# [DESIGN-starter-origins] Comparing project guides with installed starters

A translated guide and a newer starter can differ for two independent reasons. A digest of the bytes
written at creation lets the next comparison identify which side changed without storing a copy of the text.

## Choosing the original

The [comparison](../../../../../packages/devkit-docs/src/devkit_docs/features/documents/usecases/skeleton.py)
looks up the project-relative path in the shared ledger first. A missing entry falls back to a
receipt digest for the same path, bundle `docs` and asset `docs-skeleton`. Equal project and installed bytes
need no original. If the bytes differ and neither store has a digest, the origin stays unknown.

## Original hash datasheet

Both files use UTF-8 JSON. Paths use forward slashes relative to the project root. Hash the exact seed
bytes with SHA-256 and encode the result as 64 lowercase hexadecimal characters. Line endings count.
For example, the three bytes `old` with no trailing newline give the digest below.

- Core repair writes `.devkit/docs-skeleton.json` after each creation. Full sync journals it together
  with the starters. The [shared codec](../../../../../packages/devkit-dist/src/devkit_dist/features/project/models/starter_origins.py)
  accepts canonical paths under `docs/` and sorts object keys by path. A missing file means an empty
  mapping. Plain full sync fills gaps from known receipt hashes. A new checkout can compare files
  using the tracked mapping even with a locally generated receipt.

```json
{"docs/README.md": "cba06b5736faf67e54b07b561eae94395e774c517a7d910a54369e1263ccfbd4"}
```

- [Sync](../../../../../packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py)
  writes the optional `seeded` array of `.devkit/installation.json` in path order. This fragment shows
  one item. Its identity combines `bundle`, asset `id` and `path`. Recreating a file refreshes
  `baseline_sha256`. An existing project file can have a record without this optional field.

```json
{"bundle": "docs", "id": "docs-skeleton", "path": "docs/README.md", "baseline_sha256": "cba06b5736faf67e54b07b561eae94395e774c517a7d910a54369e1263ccfbd4"}
```

If the ledger holds this hash, the receipt holds a different one and the project file still reads
`old`, a different installed starter yields `update`. A project edit to `customized` yields `both_changed`.

## Authority boundary

`CAP-DOCS-docs-bundle` owns repair and comparison. `CAP-DIST-workspace-ownership` governs preservation
of project edits and `CAP-DIST-sync-and-transactions` owns receipt fields and synchronization.

## Update triggers

Recheck this example when `devkit docs skeleton`, `devkit sync`, the ledger layout or the receipt
field `baseline_sha256` changes.

```bash
uv run pytest packages/devkit-docs/tests/integration/features/documents/test_skeleton.py
```
