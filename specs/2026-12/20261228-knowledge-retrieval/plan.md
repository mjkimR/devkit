---
id: PLAN-knowledge-retrieval
spec: SPEC-knowledge-retrieval
---

# Technical Plan: `SPEC-knowledge-retrieval` Find knowledge by symptom, term and topic

## 1. Constitution & Invariant Review

- AC-01. Preserve `CAP-SRCH-document-search` §§2–3 ranking, floors and model errors.
- AC-02. Keep `ADR-knowledge-entry-references` §4 and `CAP-DOCS-document-model#entry-extent`.
  Replace whole-file ranking in `CAP-DOCS-document-search#explicit-knowledge-selection` only for Knowledge alone.
- AC-03. `CAP-DOCS-document-lookup#knowledge-reads` and global/intent/documents-in-development Priority
  require source-derived discovery without a maintained index.
- AC-04. Preserve `CAP-DOCS-namespaces` §3.3, `CAP-DOCS-document-search#glossary-expansion`,
  `ADR-direct-scout-discovery` §4, global/intent/spec-history Priority and `INV-request-ownership`.
  Ranking has no role in decision discovery or ownership. No ADR conflict.

## 2. Architecture Overview & Impact

US-1 uses one transient view in the documents feature. No new dependency or resource kind.
At 533311b3, search still keys hits by path and cli.py still mounts search. The approved
`PROP-knowledge-retrieval-target` remains applicable. The architecture inventory for glossary,
Knowledge, search and embedding leaves local policy in documents and generic ranking in dist
(`ARCH-05-2-components`, `ARCH-05-1-containers`). Preserve `ARCH-08-1-agent-output` §§1–3.
Use the following existing symbols relative to the documents feature unless qualified.

- Use `models/parse.py#knowledge_entries` through indexed ranges and the same block scanner
  `devkit_agt/features/rules/models/markdown.py#scan`. The reference masker drops inline terms.
  Use `devkit_core/core/yaml.py#safe_compose` with YAML merge precedence for source lines and `models/ids.py#is_knowledge_topic` for exact topic validation.
  Use `repositories/index.py#read_only_index` and `repositories/index.py#DocumentIndex.lookup_entry`
  to preserve global identity and source diagnostics. Capture text during load so ranges and evidence agree.
- Use `usecases/owners.py#NamespaceScope` and `devkit_docs/utils/paging.py#check_page` and
  `devkit_docs/utils/paging.py#page` for existing list semantics.
- Use `usecases/search.py#load_glossary`, `usecases/search.py#expand_query` and
  `devkit_dist/features/search/services/index.py#SearchIndex.search_many`. Separate external
  spelling ownership by canonical address because merging collisions loses senses.
  Use one vector per sense because the trial showed no extra recovery with separate situations.
- Domain identity stays with `CAP-DOCS-document-model`. No lifecycle change. Design of the ranking
  algorithm stays with `CAP-SRCH-document-search`. No viewer handles change.
  The lookup and search capabilities own ordering, payloads and operational diagnostics.
  Reflect the route in `UC-find-the-right-documents`, the reference and migration guide.

## 3. Component & Interface Design

```text
current sources → selected pages and entries → knowledge / terms
                                           → expansion → search_many → pins + evidence
docs knowledge [--namespace NAME | --all-namespaces] [-n LIMIT] [--offset N]
docs terms [SPELLING] [--topic TOPIC] [same listing options]
docs search QUERY --kind knowledge [--topic TOPIC] [--query TEXT]... [--explain]
```

Use the target blueprint rows and defaults. Both text and JSON report the canonical address
of each sense. Search keeps the document ID. Callers grouping explicit Knowledge by path must
switch to address. Retain ordinary path keys for default and mixed calls. Add optional
`topic: str | None = None` to the library. Keep score, rank and ordinal semantics.

## 4. Storage & State Management

Build in memory on each invocation. Exact-text memo reads remain eligible. No schema changes.

## 5. Error Handling & Edge Cases

Reject invalid selectors with ARGUMENT_INVALID, duplicate identities with DOCS_ID_DUPLICATE
before DOCS_ENTRY_DUPLICATE (exit 2). Skip malformed entries with DOCS_DOCUMENT_INVALID.
Keep strict handling, model failures and project glossary diagnostics unchanged.

## 6. Verification & Test Plan

Run the documents integration tests with `uv run pytest packages/devkit-docs/tests/integration/features/documents`.
Compare the Planning trial with real CLI output. Check AC-01 rewrite hit@5, metadata lines, local hybrid and model failures,
AC-02 spelling ambiguity, pins, ordinals and same-file addresses, AC-03 repeated reads, edits and write monitors,
AC-04 namespace collisions, invalid selectors, history, choice independence and paging.
Run `just lint-check`, `just check`, `uv run devkit rules check` and `just test-affected --base main --tier all`.

### Planned Boundaries:
- `docs/behavior/capabilities/harness/CAP-HARN-command-mount.md` (Host-authorized command and paging inventory only)
- `docs/behavior/capabilities/documents/`
- `docs/behavior/usecases/documents/UC-find-the-right-documents.md`
- `docs/reference/development/reference/docs.md`
- `guides/MIGRATION.md`
- `packages/devkit-docs/src/devkit_docs/cli.py`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/tests/unit/features/documents/`
- `packages/devkit-docs/tests/integration/features/documents/`

### Excluded Boundaries:
- `packages/devkit-dist/src/devkit_dist/features/search/`
- `packages/devkit-development/`
