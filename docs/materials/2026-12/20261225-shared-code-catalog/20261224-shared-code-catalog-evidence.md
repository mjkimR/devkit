---
id: MAT-shared-code-catalog-evidence
title: Evidence for the shared code catalog
summary: Two verified duplicates written after their shared owner, the count of qualifying functions and a small ranking trial of lexical and hybrid search.
created_at: 2026-12-24
---

# [MAT-shared-code-catalog-evidence] Evidence for the shared code catalog

All counts and rankings are from commit `2cf8ae1c8`. `extensions/devkit-dispatch` is excluded.

## 1. Duplicates written after their owner

| Behavior | Owner | Later copy | Comparison |
| --- | --- | --- | --- |
| Atomic file replacement | `libs/devkit-core/src/devkit_core/core/files.py:51` | `packages/devkit-development/src/devkit_adaptive/features/plan/repositories/git.py:40`, added in `299d41f63` (2026-12-10) | `atomic_write_bytes` accepts the copy's `surrogateescape` bytes. The copy lacks the owner's `fsync`. |
| Paging arguments | `packages/devkit-docs/src/devkit_docs/utils/paging.py:15` | `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py:193`, public since `4f1477468` (2026-12-22) | The offset check is the same. The owner reads limit 0 as "all" and the copy requires 1 to `MAX_LIMIT`. |

In `299d41f63` the `boundary` feature of the same package calls `atomic_write_text`. Its plan built that feature by trimming an
existing one, so the two features do not form a controlled comparison.

Reviewed and not counted as harmful duplicates: the one-line JSON quoting of `devkit-agt`, which `SPEC-code-cleanup`
kept because no shared module exists there, and a one-line SHA-256 call in `devkit_adaptive`.

Not examined: every local Git helper in tests, every `tomllib` call and copies of the path and lock helpers.

## 2. Functions that qualify by import count

Method: parse the Python sources of `libs/`, `packages/`, `extensions/`, `tools/` and `bundles/`, take the public
top-level functions of `libs/` and of package `utils/` directories, and count `from ... import` statements outside tests.

| Condition | Functions |
| --- | ---: |
| All | 71 |
| Imported by at least two files | 49 |
| Imported by at least two areas | 45 |
| Imported by at least three areas | 30 |

## 3. Ranking trial

Index: the 45 functions above, each with its name and the first paragraph of its docstring. No marker text existed.
The proposal's author wrote the queries, so treat the result as a signal and not as a benchmark. A rank counts the first
hit of the expected function or its direct variant.

| Query | Expected | Lexical rank | Hybrid rank | Similarity |
| --- | --- | ---: | ---: | ---: |
| write a file safely so readers never see half of it | `atomic_write_*` | 2 | 1 | 0.428 |
| replace file content without corruption on crash | `atomic_write_*` | 1 | 1 | 0.376 |
| validate limit and offset arguments | `check_page` | 2 | 3 | 0.350 |
| reject bad pagination options | `check_page` | none | 2 | 0.263 |
| prevent two processes from running at the same time | `file_lock` | none | 2 | 0.249 |
| mutual exclusion between processes | `file_lock` | none | 3 | 0.197 |
| list uncommitted changes in the working tree | `dirty_paths` | none | 3 | 0.271 |
| execute a git subcommand | `run_git*` | 2 | 1 | 0.557 |
| make sure a path does not escape the root directory | `resolve_within` | none | 4 | 0.418 |
| read yaml metadata at the top of a markdown file | `frontmatter` functions | 3 | 1 | 0.492 |

"None" means outside the first five. Lexical ranking gave 1 first place and 5 in the first three. Hybrid ranking gave 4
and 9. Two Korean queries for `atomic_write_*` and `file_lock` failed in both modes.

Unrelated queries still returned a function. Their highest similarity:

| Query | Similarity |
| --- | ---: |
| translate text into Japanese | 0.496 |
| parse a CSV invoice | 0.376 |
| retry an HTTP request with exponential backoff | 0.303 |
| render a bar chart in the browser | 0.287 |
| resize an image thumbnail | 0.232 |
| compute monthly payment interest | 0.222 |
| send an email notification to a customer | 0.193 |
| play an audio clip | 0.142 |

The two ranges overlap, so a similarity floor alone cannot answer "nothing fits".
