---
sources:
  CAP-DOCS-contract-evidence: 5a954f19cead709e569a7a2ff65ecdfa63152529
  CAP-DOCS-document-lookup: c52d4d86380d2d79efdc2706986e3c44d7df26a6
  CAP-DOCS-document-model: 8f3d59e91f4078c12a29059da83f0398d16ddf41
  CAP-TRACE-code-entrypoints: 0b76df0e3cc265231eb99f9f1ba5909dbfa1520b
title: Traceability
---

# Traceability

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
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

- [CAP-TRACE-code-entrypoints](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/documents/CAP-DOCS-document-lookup.md)
- [CAP-DOCS-contract-evidence](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/documents/CAP-DOCS-contract-evidence.md)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/documents/CAP-DOCS-document-model.md)
