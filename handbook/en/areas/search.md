---
sources:
  CAP-DIST-context-and-playbooks: 9fd60fd845102f2782e64a837f6b3e385536edd6
  CAP-DOCS-document-search: 5684638c0cdbdd852933ff99c94bd4f4f738613e
  CAP-SRCH-document-search: 6a356b840a073d18fed0259b95ca8610971bf14b
title: Search
---

# Search

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Choose the command by what you need to find.

```sh
uv run devkit docs search "link integrity between documents" --kind capability
uv run devkit playbook search "review open feedback" --limit 3
```

Document search ranks the ID and English summary. The title, area and body also count for lexical matches
in any language. For a specific document, start with [its ID or path](../journeys/find-the-right-documents.md).
Playbook search ranks only the synchronized name and description. Use an English query in Latin script
of at most 512 UTF-8 bytes. A search result never runs a playbook.

## Interpret the ranking

The result names the mode that ran. Both commands default to `--mode auto`, which uses `hybrid` when the
search dependencies and model are installed and `lexical` when they are missing.

| Mode | What contributes to a hit |
| --- | --- |
| `lexical` | BM25 matches words after folding case and Latin accents. Punctuation and underscores separate words. |
| `dense` | The local English model compares query and metadata by cosine similarity. |
| `hybrid` | Reciprocal Rank Fusion combines positions from the two rankings. |

For `dense` and `hybrid`, the default similarity floor is `0.35`. Add the `search` extra to your project's
existing requirement, for example `devkit-docs[search]` or `devkit-spec[search]` for documents.
Explicit model modes fail when dependencies are missing. An invalid model raises `SEARCH_MODEL_INVALID`
even in `auto`. Use `--mode lexical` to search without loading it.

## Match the project's vocabulary

Document search expands synonyms from `docs/steering/glossary.yaml` and then selected packages'
`docs/packages/<name>/steering/glossary.yaml` files in namespace-name order. This lets a local term
find an English summary. Files in unselected namespaces have no effect.

## Sources

- [CAP-SRCH-document-search](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/search/CAP-SRCH-document-search.md)
- [CAP-DOCS-document-search](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/documents/CAP-DOCS-document-search.md)
- [CAP-DIST-context-and-playbooks](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md)
