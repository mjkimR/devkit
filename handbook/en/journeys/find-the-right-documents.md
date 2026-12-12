---
sources:
  ADR-repository-viewer: e4f57b5f552ca6e924f7e90386494512b91e222a
  CAP-DOCS-document-lookup: 5372f3ba542eace4ab82a470c207fa4baa2486c1
  CAP-DOCS-document-model: b0efc1008d8494cd84cafad183ca6c4797681667
  CAP-DOCS-document-search: 5684638c0cdbdd852933ff99c94bd4f4f738613e
  CAP-DOCS-namespaces: c47122e36df29009aeb7231720ba5e831b4b27ba
  UC-find-the-right-documents: 2e86a30a9a185e3efb9bd6f6a95acd2f131439e4
title: Find the right documents
---

# Find the right documents

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Start with the most specific clue you have. These examples use devkit's own documents.

| Starting point | Command |
| --- | --- |
| Document ID or alias | `uv run devkit docs resolve CAP-DOCS-document-model` |
| A particular rule | `uv run devkit docs resolve 'CAP-DOCS-document-model#archive-placement'` |
| Code you plan to change | `uv run devkit docs list capability --file packages/devkit-docs/src/` |
| A question | `uv run devkit docs search "archive placement" --kind capability` |

Read the path and status in the result. A rule lookup also gives a line number.
[Search](../areas/search.md) pins exact ID, alias, path or filename matches first.
For design bundles use the ID or bundle path. The shared filename `design.md` cannot identify one design.

## Follow the relevant links

```sh
uv run devkit docs refs CAP-DOCS-document-model
uv run devkit docs refs CAP-DOCS-document-model --direction in
uv run devkit docs refs ADR-repository-viewer --supersedes --direction in
```

The first command lists outgoing references. The second shows who cites the document.
For a decision, the third shows what replaced it and which clauses changed if the replacement was partial.
Follow `[NEXT_CMD: ...]` for more results. Read the relevant sections and cite the full ID.

## Widen the search if needed

- Inside a registered package, `list` and `search` include its namespace and global documents.
  Use `--all-namespaces` for cross-package impact. `resolve` and `refs` already span the repository.
- Add `--history` for retired documents, superseded decisions, completed spec bundles and other settled records.
  Direct ID lookup still works for historical documents.
- For `DOCS_RULE_UNRESOLVED`, resolve the capability alone and check the rule's current name.
  For `DOCS_ID_UNRESOLVED`, search by intent. If an ID or rule is duplicated, inspect the reported locations
  and fix the ambiguity before choosing a target.

## Sources

- [UC-find-the-right-documents](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/documents/UC-find-the-right-documents.md)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/documents/CAP-DOCS-document-lookup.md)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/documents/CAP-DOCS-document-model.md)
- [CAP-DOCS-document-search](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/documents/CAP-DOCS-document-search.md)
- [CAP-DOCS-namespaces](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/documents/CAP-DOCS-namespaces.md)
- [ADR-repository-viewer](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/decisions/2026-11/20261102-repository-viewer.md)
