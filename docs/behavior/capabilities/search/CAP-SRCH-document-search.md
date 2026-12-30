---
id: CAP-SRCH-document-search
title: "Document Search"
summary: "Ranks caller-supplied documents with BM25, embeddings or both and combines independent queries with per-hit rank evidence."
area: search
status: active
entrypoints:
  - packages/devkit-dist/src/devkit_dist/features/search/services/index.py
created_at: 2026-10-17
---

# [CAP-SRCH-document-search] Document Search: Overview

`devkit_dist.features.search` ranks a caller's documents against a query: lexically (BM25), densely (embedding similarity) or both (hybrid). It is SDD-agnostic: it knows documents only as an id, metadata text and an optional body. Choosing which documents to rank (scopes, namespaces) and pinning exact id matches are the caller's job. Quick reference: [reference.md](../../../reference/development/reference/search.md).

Scope: all
Applies: global/intent/english-search

## 1. Document Model

| Field | Read by | Purpose |
| --- | --- | --- |
| `id` | (result) | Unique within an index; ties rank by id. |
| `metadata` | lexical and dense | The text written for finding the document: a title and description, usually from frontmatter. It SHOULD be written in English. |
| `body` | lexical only | Optional; any language. |

The embedding model is English-only, so dense ranking reads only `metadata`. A repository whose documents are in another language stays searchable by giving each document English frontmatter metadata; its body still contributes to BM25.

## 2. Modes

| Mode | Ranking | Needs |
| --- | --- | --- |
| `auto` (default) | `hybrid` when the dense dependencies are installed, else `lexical` | Nothing |
| `lexical` | BM25 over `metadata` and `body` | Standard library only |
| `dense` | Cosine similarity of the query vector and each document's `metadata` vector | the `search` extra |
| `hybrid` | Reciprocal Rank Fusion (`k = 60`) of the lexical and the dense ranking | the `search` extra |

The lexical ranking keeps documents whose BM25 score is positive and at least `min_score`, the dense ranking those whose cosine similarity is positive and at least `min_similarity` (both `0` by default); a hybrid hit appears in at least one of the two, and its base score is the fused value, `sum(1 / (60 + rank))`. Results are ordered by score, then id. A static model gives most unrelated texts a positive similarity, so a caller that shows hybrid results SHOULD set `min_similarity`; `devkit playbook search` uses `0.35`, which kept the hybrid gain while dropping the long tail.

`auto` lets callers search without caring what is installed: `SearchIndex.resolve_mode` loads the model on the first `auto` search and resolves to `hybrid`, or to `lexical` when numpy, tokenizers or the model package is not installed (`SEARCH_EXTRA_MISSING`, `SEARCH_MODEL_NOT_FOUND`). Only `auto` falls back: an explicit `dense` or `hybrid` without the extra MUST raise. A broken model package MUST raise `SEARCH_MODEL_INVALID` in every mode that loads the model (`auto`, `dense`, `hybrid`); `lexical` never loads it. A caller MUST report the resolved mode with its results, so the kind of ranking is never hidden.

A caller may supply `hybrid_boost` to `SearchIndex`. For a nonempty hybrid ranking the callback receives
the query and the ordered base hits. Add the returned nonnegative score for each matching ID before
ordering and cross-query voting. Ignore unknown IDs and negative additions.
Without a callback the base scores stand. Lexical and dense searches skip the callback.

Dense ranking does not replace BM25: alone it ranked slightly below BM25, while hybrid raised recall, leaving the first hit unchanged. It finds documents whose wording differs from the query's.

### Multiple queries

`SearchIndex.search_many` accepts a nonempty sequence of prepared nonblank strings.
A bare string, empty sequence or blank member raises `ValueError` before ranking.
The result contains the resolved mode and the complete ranking. The caller chooses any limit.

1. **Independent rankings**: WHEN given several queries, the index MUST rank each distinct string
   once against the same documents with one resolved mode and the single search's floors.
2. **Shared encoding**: WHEN dense or hybrid ranking runs, the index MUST reuse one encoding
   of the corpus metadata for the whole batch.
3. **Single formulation**: WHEN only one distinct string remains, the index MUST preserve the
   single search's order and scores.
4. **Cross-query score**: WHEN more than one distinct string remains, the index MUST sum
   `1 / (1 + rank)` for each hit over the complete rankings that contain it, in first occurrence
   order, with ranks starting at one.
5. **Batch ordering**: The index MUST return each matching caller ID once by decreasing unrounded
   score then ascending ID, with contributions in input order. Each contribution gives the
   one-based ordinal of the string's first occurrence and its hit's one-based rank.

The outer score measures agreement between queries. Within a hybrid search the offset stays 60.
See `packages/devkit-dist/tests/integration/features/search/test_search_many.py`.

## 3. Lexical Ranking

**Tokenizer.** Text is casefolded and decomposed (NFKD); the combining diacritical marks U+0300 to U+036F are removed and the rest is composed again (NFC). Words are runs of letters and digits; `_` and every other character separate them. `Café` gives `cafe`, `RULE-file_length` gives `rule`, `file`, `length`, and Hangul, kana and other scripts keep their letters. There is no stemming or stop-word list.

**BM25.** `k1 = 1.5`, `b = 0.75`, IDF `ln(1 + (N - n + 0.5) / (n + 0.5))` (always positive), and each distinct query term counted once. A document's lexical text is its `metadata` and `body` joined by a newline.

## 4. Dense Ranking

**Model.** The default model is `potion-base-8m`: [potion-base-8M](https://huggingface.co/minishlab/potion-base-8M), a static Model2Vec distillation of `BAAI/bge-base-en-v1.5` (English, 256 dimensions, 29,528 tokens), converted to float16 (15 MB). A static model has no network: a text's vector is the mean of the embedding rows of its tokens. float16 and float32 rank identically; the smaller potion-base-4M and 2M models rank within noise on devkit's documents but score lower on MTEB retrieval.

**Encoding.** The text is tokenized with the model's tokenizer (no special tokens), unknown tokens are left out, the first `max_tokens` (512) tokens are kept, their rows are averaged in float32 and the mean is scaled to unit length. A text without tokens, or whose rows cancel out, gets the zero vector and therefore matches nothing. Keeping the first 512 tokens ranked better than embedding a whole document or its sections separately.

**Model packages.** A model ships as a data-only Python package that registers its module under the `devkit.embedding_models` entry-point group; the files sit next to the module's `__init__.py`:

| File | Content |
| --- | --- |
| `model.json` | `name`, `max_tokens`; the default package also pins its source (`repository`, `revision`, SHA-256 per source file) and the SHA-256 of each shipped file |
| `tokenizer.json` | A Hugging Face `tokenizers` file |
| `model.safetensors` | One tensor, `embeddings`, of shape `[vocabulary, dimensions]`, `F16` or `F32`; memory-mapped read-only |

`devkit_dist.features.search` ships in `devkit-dist`. `devkit-embed` provides `potion-base-8m` and is installed by its `search` extra (`devkit-dist[search]`; `devkit-agt[search]` requires it) together with `numpy` and `tokenizers`. A missing extra is `SEARCH_EXTRA_MISSING`, whose `[FIX]` adds the extra to the devkit requirement the project declares, `devkit-agt[search]` or `devkit-dist[search]`, never a second requirement (`ADR-package-ownership-and-release-version`). Another model needs only another package registering another name; `SearchIndex(..., model="<name>")` selects it. A name registered by two packages is `SEARCH_MODEL_INVALID`.

**Cost.** numpy and tokenizers are imported on the first dense, hybrid or `auto` search, and MUST NOT be imported on `import devkit_dist.features.search` or a `lexical` search (a test enforces this). The first dense search pays those imports and the model load once; embedding a corpus's metadata texts takes milliseconds. An index embeds its documents once, on its first dense or hybrid search. There is no vector cache across processes.

## 5. Building the Model Package

The package lives in `models/devkit-embed`, outside the uv workspace; its prebuilt wheel is committed under `models/devkit-embed/wheels/` and referenced via the local path source in `[tool.uv.sources]` of `devkit-dist` and the repository root. Workspace commands, tests and sandboxed runs therefore need no network. The raw weights and tokenizer source files are not committed directly: `just model-build` runs `scripts/fetch_model.py`, which downloads each file from the pinned Hugging Face revision, checks its source SHA-256, rounds the float32 embeddings to float16 (round to nearest even, deterministic) with an 8-byte aligned canonical header, checks the output SHA-256 against `model.json` and moves the file into place (files that already match are left alone), then builds the wheel into `dist/model/`. The package's Hatch build hook MUST refuse to build a wheel whose files are missing or do not match `model.json`; an editable install builds without them, and a dense search then reports `SEARCH_MODEL_INVALID`. The build SHOULD be reproducible: a rebuild from the same `model.json` matches the committed wheel byte for byte.

Licensing: potion-base-8M and bge-base-en-v1.5 are MIT licensed; the package ships the MIT license of Model2Vec as `LICENSE` and the provenance in `NOTICE`.

## 6. Module Layout

`devkit_dist.features.search` uses `devkit_core`, distribution project support and `devkit.advisory`; `devkit_dist.features.distribution` ranks `devkit playbook search` with it (`CAP-DIST-context-and-playbooks`).

The source lives in `packages/devkit-dist/src/devkit_dist/features/search/`, laid out by layer; its `SearchError`
hierarchy has one class per code ([reference](../../../reference/development/reference/search.md#error-codes)).
