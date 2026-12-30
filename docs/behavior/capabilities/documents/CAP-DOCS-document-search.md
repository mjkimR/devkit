---
id: CAP-DOCS-document-search
title: Document Search
summary: "Ranks documents or individual Knowledge senses for one or more queries, expands glossary terms, pins exact matches and explains the evidence for each returned hit."
area: documents
status: active
usecases:
  - UC-find-the-right-documents
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py
  - libs/devkit-core/src/devkit_core/core/yaml.py
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/search.py
created_at: 2026-10-13
---

# [CAP-DOCS-document-search] Document Search

## 1. Summary

`devkit docs search` finds documents by meaning when the exact ID is not known. The ranking is devkit's
(`CAP-SRCH-document-search`); devkit-docs adds the document search policy on top
(`ADR-document-system`): which documents are candidates, which fields are embedded, passage ranking, exact-match pinning and glossary
expansion. Going from a known ID to its path stays `devkit docs resolve` (`CAP-DOCS-document-lookup`).

Scope: all
Applies: global/intent/spec-history

Scope: all
Applies: global/intent/documents-in-development

## 2. Scope & Boundary

- **In-Scope**: candidate and topic selection, Knowledge address evidence, field policy, pinning, glossary expansion, mode selection, the command's
  options, text and JSON output, and error codes.
- **Out-of-Scope** (Non-Goals):
  - The ranking algorithms themselves (tokenizer, BM25, embedding model, fusion): devkit's `devkit_dist.features.search`.
  - Embedding titles, areas or bodies for ordinary whole-document search. Scope Excluded: only the ID and the `summary` go to the dense ranking.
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
2. **Fields**: Search MUST rank whole documents unless the explicit set of kinds is knowledge alone.
   For whole documents, a document's ID and its English `summary` are its metadata, ranked lexically and densely (the ID alone
   for a document without a summary). The title, the area and the body after the frontmatter are ranked lexically
   only, in any language. A valid Adaptive workspace without a summary uses the ID-only metadata fallback under `CAP-DOCS-document-model#summary`.
   In Knowledge-only search, each page contributes its English summary and all `when` situations
   together as metadata. Its title, terms and body add lexical text. Each glossary entry contributes
   its name and definition as metadata. Its alternate terms, translations, situations and remaining
   entry prose add lexical text. Rank metadata both densely and lexically. Use one vector per page
   or entry when embedding.
3. **Pinning**: WHEN a trimmed original query matches a candidate's ID, alias, workspace-relative path
   or file name case-insensitively, search MUST pin that document once ahead of ranked results by
   earliest matching member then path, with `pinned=yes` and `score=-` (JSON `null`).
   Shared layout anchor names such as `design.md` are excluded from file-name matches.
   In Knowledge-only search, resolve the parent ID or alias globally and return it only within scope.
   A full address pins just the entry with that exact case-sensitive key. A missing key pins nothing.
   A matching glossary document pins the parent alone as a separate direct result without a rank
   or vector. Break remaining path ties by canonical address.
4. **Glossary expansion**: search MUST read optional project-owned `docs/reference/background/glossary.yaml` followed by the
   selected registered namespaces' `docs/packages/<name>/reference/background/glossary.yaml` files in namespace-name order,
   through the shared `devkit_core.core.yaml` LibYAML safe parser (`ADR-namespace-steering-registers`). Explicit or
   detected namespace selection includes global and that namespace; `--namespace global` reads only global;
   all-namespace selection reads global and all registered namespace files. Unselected and unregistered files MUST
   NOT affect expansion or errors. Missing files contribute no terms. Terms and query are
   compared as the words of devkit's `tokenize` (casefolded, split on `-`, `_`, `.` and other non-word characters,
   Latin accents dropped), so `Work_Scope` matches the term `work-scope` and `cafe` the term `café`. When the query
   contains every word of a term of a cluster, consecutively and in order, the whole cluster (`primary` plus
   `synonyms`) is appended, minus terms whose words the query already contains. Useful for terms in another language.
   Terms of different clusters that tokenize to the same words (`C++` and `C#` are both `c`) expand to the union of
   their clusters, in file and term order, so no cluster is lost. Without a selected file there is no project expansion. If the PyYAML LibYAML binding is unavailable while reading the file, search MUST fail with `YAML_BINDING_UNAVAILABLE` and exit `2`; it MUST NOT report `DOCS_GLOSSARY_INVALID` or fall back to Python parsing.
5. **Modes**: `--mode auto` (default) is `hybrid` when devkit's search extra is installed
   (`uv add 'devkit-docs[search]'`, which adds `devkit-agt[search]`; `devkit-development[search]` includes it), else
   `lexical`. `lexical`, `dense` and `hybrid`
   force one; an explicit `dense` or `hybrid` without the extra MUST fail with devkit's `SEARCH_EXTRA_MISSING`.
   `[SEARCH: ... mode=]` names the ranking that ran, never `auto`.
6. **Similarity floor**: `--min-similarity` (default `0.35`, the floor of devkit's playbook search) drops the long
   tail of the dense ranking in `dense` and `hybrid` modes.
7. **Limit**: `--limit/-n` (default `10`, `0` for all) caps the hits, pinned ones included. A negative limit MUST fail
   with `ARGUMENT_INVALID`.
8. **Query**: IF the joined positional words or an additional query are blank after trimming,
   THEN search MUST reject the request before loading documents with `ARGUMENT_INVALID` targeting
   `QUERY` or `--query` respectively, exit 2 and no result list.
9. **Read-only batch**: WHERE any `--query` is supplied, search MUST leave indexes and parse memos untouched
   even for duplicate inputs or errors, using the strict UTF-8 supplied-reader contract
   (`CAP-DOCS-document-model#memo-writes`).
10. **Separate expansion**: WHERE `--query` is supplied, search MUST expand each distinct trimmed
    input independently once with the same selected glossaries and rank each distinct expansion once.
    Both comparisons use case-sensitive string equality. Pins use originals only.
11. **Combined results**: Search MUST apply the limit once to the pins followed by the remaining
    ranked results in order, retaining every rankable candidate including pins when computing ranks.
    Use full canonical addresses as unique ranking keys for Knowledge-only search and paths otherwise.
12. **Match evidence**: WHERE `--explain` is supplied, search MUST report the contributing ranks and
    matching original members of each returned hit as specified in §4.

13. **Explicit knowledge selection**: WHEN search includes `--kind knowledge`, it MUST use the non-writing
    read of `CAP-DOCS-document-lookup#knowledge-reads` throughout, including mixed selections.
14. **Search topic**: IF `--topic` violates `CAP-DOCS-document-model#knowledge-names` or accompanies
    any selection other than Knowledge alone, THEN search MUST exit 2 with `ARGUMENT_INVALID` before ranking.
15. **Address candidates**: WHERE selection is Knowledge-only, search MUST select the same senses
    as `CAP-DOCS-document-lookup#sense-lookup` within the namespace and optional exact topic
    before expansion and ranking. Apply `CAP-DOCS-document-lookup#ambiguous-source-identity`.
16. **Independent vocabularies**: WHERE selection is Knowledge-only, search MUST match each contiguous
    token sequence in the original input against selected spellings. A project trigger takes priority.
    A trigger shared by multiple selected addresses adds no Knowledge terms. For each unique match,
    append missing spellings after project additions in address then source order, once per token
    sequence. Never match additions again. Preserve the votes of **Separate expansion**.
17. **Knowledge hit context**: WHERE selection is Knowledge-only, search MUST identify each hit by
    canonical address, topic, source section, path, line and reason as described in §4.2.

### Hybrid passage ranking

For each distinct expansion, start with the scoped hybrid ranking of `CAP-SRCH-document-search`.
Boost only its first 60 hits, independently of the requested output limit.
Keep every eligible hit for voting. Rerank by descending adjusted score and then by ascending ranking key
before computing contributions. Exact pins retain their original precedence.
Lexical and dense modes keep their original scores.

The boost rewards specific English terms in the title, summary and ID, terms occurring together under
a matching heading, repeated passages and references from other selected documents.
Frequency and reference counts use only the selected scope. Repetition and reference bonuses are capped.
Knowledge pages use the summary and situations together. Glossary entries use their own name, definition
and entry text. Their parent does not lend them another entry's evidence.
An expansion without informative English terms or digits keeps its hybrid order.

## 4. Interfaces & Data Contracts

### 4.1 Command

```text
devkit docs search QUERY... [--query TEXT]... [--explain] [--kind KIND]... [--topic TOPIC] [--history] [--namespace NAME | --all-namespaces]
    [--mode auto|lexical|dense|hybrid] [--limit/-n N] [--min-similarity F] [-w ROOT] [--format text|json]
```

The words of `QUERY...` are joined with single spaces, and the joined query must not be blank. `KIND` is one of the
document kinds of `CAP-DOCS-document-model`. Each `--query` adds one independent member after
the positional query. The agent supplies the rewrites. Without extras the original positional
string goes through glossary expansion without trimming. `CAP-SRCH-document-search` §2 defines
the combined ranking over the keys in §3.

```bash
devkit docs search "link integrity between documents"
devkit docs search CAP-CORE-search                  # an exact ID, alias, path or file name is pinned first
devkit docs search "cache policy" --kind decision --kind capability --history
```

### 4.2 Text Output

```text
[SEARCH: query="cache policy" mode=hybrid count=2]
[HIT: ADR-cache score=0.0328 pinned=no kind=decision status=accepted path=docs/direction/decisions/2026-10/20261001-cache.md title="Cache derived data"]
[HIT: CAP-CORE-search score=0.0161 pinned=no kind=capability status=active path=docs/behavior/capabilities/core/CAP-CORE-search.md title="Document search"]
```

`[SEARCH: query= mode= count=]` comes first, then one `[HIT: <id> score= pinned= kind= status= path= title=]` per
canonical address for Knowledge-only search or per path otherwise, best first.
`score` has four decimals; a hit also carries `namespace=` (before `title`) in a workspace that
registers namespaces.

With extras, the header adds `queries=N` for the total supplied member count unless explained.
An explained batch prints `[QUERY: ordinal= query= expanded= vote=]` for each member immediately
after the header instead. With `--explain`, each hit is followed by its matching
`[CONTRIBUTION: ordinal= rank=]` and `[PIN: ordinal= reason=]` rows, if any.

For Knowledge-only search the hit retains the parent ID and adds `address`, `topic`, `section`,
`line` and `reason`. Direct pins use section `address`, the declaration line and the first pin
reason, including `id` or `alias` for a fragment. Dense hits and hybrid hits without lexical
overlap use `metadata` and `dense`, pointing to the summary or entry heading.

For lexical evidence, prefer a passage containing a complete token sequence of a contributing
original (`phrase`). Otherwise maximize distinct overlapping words from one contributing
expansion (`words`). Break ties by original ordinal, then section in order of `situation`,
`spelling`, `summary` or `definition`, `body`, then earliest line within that address.
With `--explain` print the query row even for one input. Each added spelling produces
`[ADDITION: ordinal= term= origin=]` with origin `project` or the contributing canonical address.

### 4.3 JSON Keys

`query`, `expanded` (the query after glossary expansion), `mode` (the ranking that ran), `namespace` (the selection,
`null` for every namespace), `hits` (document records `id`, `kind`, `path`, `status`, `title`, `area`, `summary`, `namespace`,
plus `score` and `pinned`), `notices`.

With extras, `query` and `expanded` still describe member one. The additional `queries` array
lists every supplied member in order as `{query, expanded, vote}`. The query preserves the
original spelling and whitespace. The vote is the first original ordinal with this expansion.

With `--explain`, each returned hit adds two arrays, empty when there is no corresponding evidence.
`contributions` holds `{ordinal, rank}` for each voting expansion that ranked the hit, including a rankable pin.
The key is the canonical address for Knowledge-only search and the path otherwise. `pins` holds `{ordinal, reason}` for every matching original, taking the first
reason in `id`, `alias`, `path`, `filename` order. Both use input order. Ordinals and ranks
start at one, including when the positional query stands alone.

Knowledge-only hits add the same source fields as text. With `--explain`, `queries` is present
even for one input and each member adds `additions`, an array of `{term, origin}` in append order.
A direct glossary parent pin has empty contributions.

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
| `DOCS_GLOSSARY_INVALID` | `ERROR` (`INPUT_ERROR`) | `GlossaryInvalidError` | A selected global or registered namespace `reference/background/glossary.yaml` cannot be read or is not `terms: [{primary, synonyms}]`; target and fix name that actual file. Exit `2`. |
| `YAML_BINDING_UNAVAILABLE` | `ERROR` (execution failure) | `YamlBindingUnavailableError` | PyYAML has no usable LibYAML binding when a YAML read begins; exit `2`, before glossary validation. |

devkit's `SEARCH_EXTRA_MISSING` and `SEARCH_MODEL_NOT_FOUND` pass through for explicit dense or hybrid searches
(`auto` falls back to lexical); `SEARCH_MODEL_INVALID` passes through for every mode that loads the model (`auto`,
`dense`, `hybrid`), never for `lexical`; `ARGUMENT_INVALID` for a blank query, a negative `--limit`, an invalid topic selection or an invalid namespace
selection; `DOCS_CONFIG_INVALID` for a malformed `[tool.docs]` table. Unreadable documents are
`DOCS_DOCUMENT_INVALID` warnings. Exit codes: `0` success (also with no hit for a non-blank query), `2` an error,
warnings `1` only under `--strict`.

### 4.6 Library

`devkit_docs.features.documents.usecases.search.search_documents(index, query, kinds=..., history=..., mode=..., limit=..., min_similarity=...,
accept=..., glossary_paths=..., extra_queries=(), topic=None)` returns `SpecSearchResult` (`query`, `expanded`, `mode`, `queries`, `hits` of `SpecHit`: `document`, `score`,
`pinned`, `contributions`, `pins` and optional `source` with the Knowledge hit fields). The result also carries projection `warnings` and query members expose `additions`. A bare string for `extra_queries` or a blank member raises `ValueError`
before ranking. The helper exposes all members and hit evidence regardless of CLI rendering.
`accept` narrows candidates further (a namespace selection). `load_glossary`, `expand_query` and
`metadata` (the embedded text) expose the policy steps. `load_glossary(root)` defaults to the global file;
`load_glossary(root, paths)` merges the supplied paths. The search use case supplies paths from its existing
namespace selection; a library caller selecting candidates with `accept` supplies matching glossary paths explicitly.

The search extra uses the 0.x Tokenizer API. Its dependency owner, devkit-dist, requires
`tokenizers>=0.20,<1` for compatibility with the vocabulary check during model loading.
