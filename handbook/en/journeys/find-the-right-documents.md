---
sources:
  ADR-repository-viewer: 03ec044583fc80329b9ceb0009e92bf68436a59a
  CAP-DOCS-document-lookup: c52d4d86380d2d79efdc2706986e3c44d7df26a6
  CAP-DOCS-document-model: 8f3d59e91f4078c12a29059da83f0398d16ddf41
  CAP-DOCS-document-search: 32c3a197358562df072dfc395612682785f28677
  CAP-DOCS-namespaces: 70df69e04ebc6f2893cb8beb5eff4bf89388d7d0
  UC-find-the-right-documents: e509c3bcb7ccafef74d3749d11803be4415dab84
title: Find the right documents
---

# Find the right documents

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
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

## Trace indirect impact

To find documents that cite a capability directly or through one other document, run
`uv run devkit docs graph paths CAP-DOCS-document-model --direction in --depth 2 --limit 10`.
The graph includes current documents across all namespaces by default.

Each `[PATH]` lists the numbers of the `[HOP]` records it uses. To read the original citations,
replace `HANDLE` in `uv run devkit docs graph detail HANDLE` with a hop's `handle` value.
If the citations changed, rerun the listing to get a fresh handle.

For a UX document, use `uv run devkit docs graph paths UX-ID --matrix step-element` with its ID to
map use case steps to interface elements. Use `--matrix element-action` to check available actions.
Omit `--depth` in both views.

Only custom read-only Cypher queries need the optional graph engine.
Run `uv run devkit docs graph schema` for the supported relationships and a query example.

## Widen the search if needed

- Inside a registered package, `list` and `search` include its namespace and global documents.
  Use `--all-namespaces` for cross-package impact. `resolve` and `refs` already span the repository.
- Add `--history` for retired documents, superseded decisions, completed spec bundles, returned Adaptive attempts
  and other settled records. Direct ID lookup still works for historical documents.
- If a request was picked up and its proposal ID no longer resolves, look for that ID in the `pickup.yaml` files under `specs/`.
  Follow the return links between attempts to the current owner. `resolve` and `refs` do not follow these records.
  If a link is missing or two owners compete, treat ownership as unresolved.
- For `DOCS_RULE_UNRESOLVED`, resolve the capability alone and check the rule's current name.
  For `DOCS_ID_UNRESOLVED`, search by intent. If an ID or rule is duplicated, inspect the reported locations
  and fix the ambiguity before choosing a target.

## Sources

- [UC-find-the-right-documents](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/usecases/documents/UC-find-the-right-documents.md)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/documents/CAP-DOCS-document-lookup.md)
- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/documents/CAP-DOCS-document-model.md)
- [CAP-DOCS-document-search](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/documents/CAP-DOCS-document-search.md)
- [CAP-DOCS-namespaces](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/documents/CAP-DOCS-namespaces.md)
- [ADR-repository-viewer](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-11/20261102-repository-viewer.md)
