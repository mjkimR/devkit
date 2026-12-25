---
id: MAT-shared-code-catalog-map-trial
title: Trial of a grouped map in place of search
summary: An agent that read a map grouped by topic chose the correct function first in 24 of 24 tasks and avoided all ten misleading ones. A binding move to a shared owner removed the copied helper.
created_at: 2026-12-24
---

# [MAT-shared-code-catalog-map-trial] Trial of a grouped map in place of search

This trial follows `MAT-shared-code-catalog-trial`. The user rejected search as the way to find shared code, because its result
depends on the query. It reuses the tasks and markers of that trial, on the same model.

## 1. Why search fell short

The first trial indexed only the 45 marked functions. With all 2558 top-level functions in the index, hybrid ranking gave:

| Indexed text | First | First three | First five, of 24 |
| --- | ---: | ---: | ---: |
| Name and docstring | 11 | 14 | 15 |
| With marker text on the 45 functions | 15 | 20 | 23 |

Marker text matters once the index is large. The earlier conclusion that markers bring little came from the small index.

## 2. Reading a map

One agent per map read the whole map and the 48 Python task texts, and named the function to use or none. It saw no source.

- **Topic map**: the 45 marked functions under six topics with summary, `USE_WHEN` and `NOT_WHEN`. 12 KB.
- **Name map**: the names of all top-level functions by feature and module, without markers. 46 KB.

| Method | Correct function first, of 24 | Misleading function avoided, of 10 | "None" recognized, of 14 |
| --- | ---: | ---: | ---: |
| Search over the 45 marked functions, hybrid | 20 | Not decided by a ranking | Not decided by a ranking |
| Topic map | 24 | 10 | 13 |
| Name map | 20 | 8 | 13 |

- One name-map answer named the correct function with a wrong module path and counts as a miss.
- The name map led to `changed_paths` and `set_field` for tasks that their contracts exclude. The topic map
  avoided both. The maps also differ in size, grouping and summaries, so the trial does not show which part did so.

### Opening the map in steps

A third agent saw only a first screen with the topics and their function names. For each task it named the topics it would open.
Token counts come from the tokenizer of the embedding model and are approximate.

| Tasks | Needed topic opened | Topics opened per task | Mean tokens per task, first screen included |
| --- | ---: | ---: | ---: |
| 24 with a fitting function | 24 | 1.0 | 890 |
| 10 with a misleading function | 8 | 0.8 | 792 |
| 14 without a match | Not applicable | 0.07 | 325 |

The first screen takes about 270 tokens, the whole map about 3240 and the function names of the target package about 550. For
the two misleading functions whose topic stayed closed, the correct answer is not to use them. The agent did not choose
functions in this step.

### A frontend map in steps

A fourth agent chose topics for the 18 frontend tasks from a first screen with 15 symbols under three topics. It then opened
only the chosen topics and named a symbol or none.

- It named the correct symbol first in 12 of 12 tasks and opened one topic for each.
- It recognized all six tasks without a match.
- The custom layout led to `useUserSearch` and the standard form to `UserSelector`. Both stand in the same topic.

### Private helpers of a large package

A script drew 16 functions outside `cli/` directories with at least 60 syntax nodes from the 734 top-level functions of `devkit-agt`. One agent wrote a task for each
without its name. Two others saw these tasks and six without a match.

| Step shown | Tokens | Function first, of 16 | Among the choices, of 16 | "None" recognized, of 6 |
| --- | ---: | ---: | ---: | ---: |
| All function names by file | 4440 | 11 | 13 | 6 |
| Features with file names, then up to three opened files | 910 | 4 | 8 | 6 |

The agent found the function in every file that it opened. File names did not lead it to the other eight files. Two sampled functions stand in a file
named `cli.py`.

| Package | Functions | Tokens for all names |
| --- | ---: | ---: |
| `devkit-agt` | 734 | 4420 |
| `devkit-dist` | 514 | 3290 |
| `devkit-docs` | 539 | 3030 |
| `devkit-development` | 574 | 3390 |
| `devkit-adaptive` at `299d41f63` | 80 | 540 |

## 3. Removing the copy

The full-size task of the first trial ran again with a stricter table. If the behavior exists but may not be imported, the
implementer first moves it to a module both may import, updates every caller and then uses it. No local copy may stand in.

| Runs, three each | How existing code is found | New copy of the commit lookup in `plan` | Non-UTF-8 file names kept |
| --- | --- | ---: | ---: |
| Earlier, without guidance | Free choice | 3 of 3 | Not run |
| Earlier, with the first table | Repository search by the agent | 3 of 3 | Not run |
| G, stricter table | Repository search by the agent | 0 of 3 | 2 of 3 |
| M, stricter table | Query over all functions with markers | 0 of 3 | 3 of 3 |
| N, stricter table | Topic map plus the function names of the target package | 0 of 3 | 3 of 3 |

- The stricter table removed the new copy of the commit lookup. The copy check reports one other copy: run M3 moved `_bundle` to a shared module and left
  the old definition in `context`.
- It worked with every way of finding code, so this task does not show an advantage of the
  map over a repository search.
- One G run chose `atomic_write_text`, which fails on a file name that is not UTF-8. The marker's `NOT_WHEN` names that case.
  One run in three is a hint and no proof.
- The tree already held two lookups, in `boundary` and `context`. The second returns `None` instead of raising an error.
  Five of the nine runs kept it separate, and the others merged both.
- Each run changed 18 to 25 existing files, tests included. Some runs also moved command-line helpers that the task did not need.

## 4. Copy check

A script compared the syntax trees of top-level functions with at least 30 nodes, ignoring the function name, decorators, local names, docstrings
and annotations. It first ignored the text of f-strings too.

- It found the copied `revision` in the original commit `299d41f63` and in all six earlier full-size replays, one of them renamed.
- With f-string text compared, it reports five groups among 2697 functions of the current tree and takes about two seconds. Four are pairs. The fifth is
  `repository` in three files of `devkit_adaptive`. The docstring of one `in_remark_store` calls it a deliberate copy.
- Without f-string text the same tree gives four groups.
- It cannot find the same behavior written differently, such as the hand-written atomic write.

## 5. Limits

- One agent read each map once.
- The map held 45 entries. Growth beyond one readable page was not tested.
- The author of the trial assigned all topics and knew the tasks.
- The frontend map held 15 symbols of a small fixture.
- For the G, M and N runs only the write of the changed-path file was executed here. The agent of one M run reported that the
  existing adaptive tests passed. The other runs were not tested.
