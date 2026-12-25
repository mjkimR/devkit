---
id: CAP-DOCS-document-search
title: Document Search
summary: "Defines devkit docs search, which ranks spec documents for a free-text query, expands global and selected namespace glossary synonyms through a required LibYAML safe parser, and narrows results by kind, history and namespace."
area: documents
status: active
usecases:
  - UC-find-the-right-documents
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py
  - libs/devkit-core/src/devkit_core/core/yaml.py
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py
created_at: 2026-10-13
---

# [CAP-DOCS-document-search] Document Search

## 1. Summary

`devkit docs search` finds documents by meaning when the exact ID is not known. The ranking is devkit's
(`CAP-SRCH-document-search`); devkit-docs adds the document search policy on top
(`ADR-document-system`): which documents are candidates, which fields are embedded, exact-match pinning and glossary
expansion. Going from a known ID to its path stays `devkit docs resolve` (`CAP-DOCS-document-lookup`).

## 2. Scope & Boundary

- **In-Scope**: candidate selection, field policy, pinning, glossary expansion, mode selection, the command's
  options, text and JSON output, and error codes.
- **Out-of-Scope** (Non-Goals):
  - The ranking algorithms themselves (tokenizer, BM25, embedding model, fusion): devkit's `devkit_dist.features.search`.
  - Embedding titles, areas or bodies. Scope Excluded: only the ID and the `summary` go to the dense ranking.
    Rationale: on benchmark documents (Korean titles and bodies, English paraphrase queries) hybrid MRR was 0.54 with
    ID, title and area embedded, 0.70 with the ID alone and 0.81 with ID and summary; embedding whole bodies ranked
    below the ID alone. When to Reconsider: a multilingual embedding model in devkit's search extra.
  - A persistent search index. Scope Excluded: candidates are read from the document index on every call.

## 3. Business Rules & Policies

1. **Candidates**: the indexed documents (`CAP-DOCS-document-model`), without historical ones
   (`CAP-DOCS-document-model#historical-documents` and `CAP-DOCS-document-model#terminal-statuses`: completed spec bundles and valid returned Adaptive attempts (live feedback excepted),
   done or dropped milestones, terminal statuses) unless `--history`, narrowed by `--kind` (repeatable) and by the
   namespace selection (`--namespace NAME`, `--all-namespaces`, default: the current directory's namespace plus the
   global documents; `CAP-DOCS-namespaces`).
2. **Fields**: a document's ID and its English `summary` are its metadata, ranked lexically and densely (the ID alone
   for a document without a summary). The title, the area and the body after the frontmatter are ranked lexically
   only, in any language. A valid Adaptive workspace without a summary uses the ID-only metadata fallback under `CAP-DOCS-document-model#summary`.
3. **Pinning**: a query equal to a document's ID, one of its declared `aliases`, its workspace-relative path or file
   name (compared case-insensitively after trimming) MUST put that document first, whatever the ranking, with
   `score=-` (`null` in JSON) and `pinned=yes`. A pinned document is not repeated among the ranked hits. A layout
   anchor file name shared by every bundle of a kind (`design.md`) MUST NOT pin; its bundle path and ID still do.
4. **Glossary expansion**: search MUST read optional project-owned `docs/reference/background/glossary.yaml` followed by the
   selected registered namespaces' `docs/packages/<name>/reference/background/glossary.yaml` files in namespace-name order,
   through the shared `devkit_core.core.yaml` LibYAML safe parser (`ADR-namespace-steering-registers`). Explicit or
   detected namespace selection includes global and that namespace; `--namespace global` reads only global;
   all-namespace selection reads global and all registered namespace files. Unselected and unregistered files MUST
   NOT affect expansion or errors. Select the layout of each required root separately. The previous
   layout uses `steering/glossary.yaml`. IF a required root mixes layouts, THEN search MUST fail with
   `CONFIG_INVALID` before reading the glossary, even without `--strict`. Missing files contribute no terms. Terms and query are
   compared as the words of devkit's `tokenize` (casefolded, split on `-`, `_`, `.` and other non-word characters,
   Latin accents dropped), so `Work_Scope` matches the term `work-scope` and `cafe` the term `café`. When the query
   contains every word of a term of a cluster, consecutively and in order, the whole cluster (`primary` plus
   `synonyms`) is appended, minus terms whose words the query already contains. Useful for terms in another language.
   Terms of different clusters that tokenize to the same words (`C++` and `C#` are both `c`) expand to the union of
   their clusters, in file and term order, so no cluster is lost. Without any selected file there is no expansion. If the PyYAML LibYAML binding is unavailable while reading the file, search MUST fail with `YAML_BINDING_UNAVAILABLE` and exit `2`; it MUST NOT report `DOCS_GLOSSARY_INVALID` or fall back to Python parsing.
5. **Modes**: `--mode auto` (default) is `hybrid` when devkit's search extra is installed
   (`uv add 'devkit-docs[search]'`, which adds `devkit-agt[search]`; `devkit-development[search]` includes it), else
   `lexical`. `lexical`, `dense` and `hybrid`
   force one; an explicit `dense` or `hybrid` without the extra MUST fail with devkit's `SEARCH_EXTRA_MISSING`.
   `[SEARCH: ... mode=]` names the ranking that ran, never `auto`.
6. **Similarity floor**: `--min-similarity` (default `0.35`, the floor of devkit's playbook search) drops the long
   tail of the dense ranking in `dense` and `hybrid` modes.
7. **Limit**: `--limit/-n` (default `10`, `0` for all) caps the hits, pinned ones included. A negative limit MUST fail
   with `ARGUMENT_INVALID`.
8. **Query**: English queries work best, since the summary is the main dense signal. A query that is empty or only
   whitespace once its words are joined MUST fail with `ARGUMENT_INVALID` (`[TARGET]` `QUERY`) and print no
   `[SEARCH: ...]` line, so a malformed query is never mistaken for a search with no hit
   (`SPEC-search-blank-query`).

## 4. Interfaces & Data Contracts

### 4.1 Command

```text
devkit docs search QUERY... [--kind KIND]... [--history] [--namespace NAME | --all-namespaces]
    [--mode auto|lexical|dense|hybrid] [--limit/-n N] [--min-similarity F] [-w ROOT] [--format text|json]
```

The words of `QUERY...` are joined with single spaces, and the joined query must not be blank. `KIND` is one of the
document kinds of `CAP-DOCS-document-model`.

```bash
devkit docs search "link integrity between documents"
devkit docs search CAP-CORE-search                  # an exact ID, alias, path or file name is pinned first
devkit docs search "cache policy" --kind decision --kind capability --history
```

### 4.2 Text Output

```text
[SEARCH: query="cache policy" mode=hybrid count=2]
[HIT: ADR-cache score=0.0328 pinned=no kind=decision status=accepted path=docs/decisions/records/2026-10/20261001-cache.md title="Cache derived data"]
[HIT: CAP-CORE-search score=0.0161 pinned=no kind=capability status=active path=docs/behavior/capabilities/core/CAP-CORE-search.md title="Document search"]
```

`[SEARCH: query= mode= count=]` comes first, then one `[HIT: <id> score= pinned= kind= status= path= title=]` per
document, best first. `score` has four decimals; a hit also carries `namespace=` (before `title`) in a workspace that
registers namespaces.

### 4.3 JSON Keys

`query`, `expanded` (the query after glossary expansion), `mode` (the ranking that ran), `namespace` (the selection,
`null` for every namespace), `hits` (document records `id`, `kind`, `path`, `status`, `title`, `area`, `summary`, `namespace`,
plus `score` and `pinned`), `notices`.

### 4.4 Glossary File

```yaml
# docs/reference/background/glossary.yaml (optional, project-owned)
terms:
  - primary: reconciliation
    synonyms: [정합성, sync]
```

The same optional file shape applies at `docs/packages/<name>/reference/background/glossary.yaml` of a registered namespace.
`terms` is a list of mappings, each with a string `primary` and an optional list of string `synonyms`.

### 4.5 Error Codes

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `CONFIG_INVALID` | `ERROR` (`INPUT_ERROR`) | `devkit_dist.base.errors.ConfigError` | The project or a selected namespace mixes layouts, so search cannot select its glossary directory. Reconcile both reported paths into one layout. |
| `DOCS_GLOSSARY_INVALID` | `ERROR` (`INPUT_ERROR`) | `GlossaryInvalidError` | A selected global or registered namespace `reference/background/glossary.yaml` cannot be read or is not `terms: [{primary, synonyms}]`; target and fix name that actual file. Exit `2`. |
| `YAML_BINDING_UNAVAILABLE` | `ERROR` (execution failure) | `YamlBindingUnavailableError` | PyYAML has no usable LibYAML binding when a YAML read begins; exit `2`, before glossary validation. |

devkit's `SEARCH_EXTRA_MISSING` and `SEARCH_MODEL_NOT_FOUND` pass through for explicit dense or hybrid searches
(`auto` falls back to lexical); `SEARCH_MODEL_INVALID` passes through for every mode that loads the model (`auto`,
`dense`, `hybrid`), never for `lexical`; `ARGUMENT_INVALID` for a blank query, a negative `--limit` or an invalid namespace
selection; `DOCS_CONFIG_INVALID` for a malformed `[tool.docs]` table. Unreadable documents are
`DOCS_DOCUMENT_INVALID` warnings. Exit codes: `0` success (also with no hit for a non-blank query), `2` an error,
warnings `1` only under `--strict`.

### 4.6 Library

`devkit_docs.features.documents.usecases.search.search_documents(index, query, kinds=..., history=..., mode=..., limit=..., min_similarity=...,
accept=..., glossary_paths=...)` returns `SpecSearchResult` (`query`, `expanded`, `mode`, `hits` of `SpecHit`: `document`, `score`,
`pinned`); `accept` narrows candidates further (a namespace selection). `load_glossary`, `expand_query` and
`metadata` (the embedded text) expose the policy steps. `load_glossary(root)` defaults to the global file;
`load_glossary(root, paths)` merges the supplied paths. The search use case supplies paths from its existing
namespace selection; a library caller selecting candidates with `accept` supplies matching glossary paths explicitly.

The search extra uses the 0.x Tokenizer API. Its dependency owner, devkit-dist, requires
`tokenizers>=0.20,<1` for compatibility with the vocabulary check during model loading.
