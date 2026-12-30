---
sources:
  CAP-DOCS-contract-evidence: b6d362775c5c2d5bd60c230da2c104c266edd839
  CAP-DOCS-document-lookup: 5760ddfb4eb9e2c3acff25445b0c56fa9a5b4815
  CAP-DOCS-document-model: 2256821eb03e9c7fe2173f56835a5c35cd0468ef
  CAP-TRACE-code-entrypoints: b1f8aee2f2162c4966a14f45d8e4f9160904246c
title: Traceability
---

# Traceability

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use `entrypoints` to point from a capability, use case or design bundle's `design.md` to the code to read first.
Domain and operations documents leave this field out.

```yaml
entrypoints:
  - src/example/engine.py
  - src/example/cli/
```

Write paths relative to the workspace root even in a package namespace. Use `/` and whole path segments.
Keep globs, absolute paths and `..` out of declarations and queries.

## Find the owner of a changed path

```sh
uv run devkit docs list --file src/example/engine.py --all-namespaces
```

This finds matching frontmatter paths, parent directories and entries below a queried directory.
The path can already be deleted. A rule's inline `Entrypoints:` names files only. Inspect those with
`uv run devkit docs show 'CAP-DOCS-document-model#logical-path'`.

## Check staged citations

After staging a document move or a rule rename, run `uv run devkit docs graph changes --staged`.
The report compares HEAD with the Git index. Check the first rows for citations that lost their target
or rule. Location-only changes appear last. A successful comparison can still report broken references.

## Repair a dead path

`RULE-code-entrypoints` checks the declared format and whether each target exists inside the workspace.
Snapshot checks also catch deletions in untouched current documents. A planned document may name future paths.
Retired documents still need live entrypoints. Put historical locations in prose with their source commit.

Restore missing code, point the declaration at the new location or drop an obsolete entry.
To find candidate paths from a spec bundle, preview them first.

```sh
uv run devkit spec entrypoints derive --spec specs/2026-12/20261208-test-sweep
```

The preview pairs task boundaries with documents named by reconciliation. It excludes managed outputs.
A wording-only edit can still produce a candidate. Keep the paths that explain the document's behavior
or mechanism. Apply reviewed pairs per document with `--target`, `--code` and `--apply`.
If an update fails, check which files were already written before retrying.

## Sources

- [CAP-TRACE-code-entrypoints](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/traceability/CAP-TRACE-code-entrypoints.md)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md)
- [CAP-DOCS-contract-evidence](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-model.md)
