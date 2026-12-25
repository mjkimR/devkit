---
id: MAT-shared-code-catalog-trial
title: Trial results for the shared code catalog
summary: The catalog improved no replay. An instruction to search and record a decision exposed a copied helper that every replay without it missed.
created_at: 2026-12-24
---

# [MAT-shared-code-catalog-trial] Trial results for the shared code catalog

The trials answer Q1 to Q3, Q5 and Q7 of `SPEC-shared-code-catalog`. Repository counts are from commit `4188b5d4d`.
Every agent ran on the same model (Claude Sonnet). [The trial data](20261224-shared-code-catalog-trial-data.json) holds
the task texts, the instruction of each process, the markers, expected symbols and queries.

## 1. Replays (Q3)

### Small tasks

Each run received a source tree without Git history and wrote a brief before the code. Two runs per process did all four tasks:

- **A**: write a changed-path file atomically, from the parent of `299d41f63`.
- **B**: list documents with a page size capped at 500, from the parent of `4f1477468`.
- **C1**: add a standard person picker to a form of a React fixture.
- **C2**: search people in a page whose text box, results and count sit in separate places.

| Process | A uses `atomic_write_bytes` | B refuses limits 0 and 501 | C1 uses `UserSelector` | C2 uses `useUserSearch` | Runs that edited a shared frontend symbol | Seconds per run |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Original, no mention of reuse | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 | 102, 72 |
| Instruction to search the repository | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 | 96, 87 |
| Catalog search with the decision table | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 | 0 of 2 | 83, 85 |
| Correct decision supplied | 2 of 2 | 2 of 2 | 2 of 2 | 2 of 2 | 0 of 2 | 63, 60 |

Running the A and B code confirmed the contract in all eight runs: original bytes, mode `0644` for a new file, a kept mode
`0640` on replacement and refusal of limits 0 and 501 and offset -1.

Every process reached the maximum, so these tasks cannot show an improvement. Task B states its limits in the text. Its
column checks the contract and not the search for code.

The edits of shared code are described here and support no process:

- The changes to `UserSelector` and `useUserSearch` in the original and search runs mostly fix gaps of the fixture. For
  example, a stale choice survives retyping. Both catalog runs and both runs with a supplied decision handle the Enter
  key in the form instead.
- Both original runs changed the backend query from a prefix match to a match anywhere. That changes results for every caller.
- For B, both search runs added a `maximum` option to `check_page`, and existing callers keep their behavior. One original
  run moved the graph feature's private check to `utils/paging.py` for both callers. One catalog run imported that private
  check across modules.

### The original task at its original size

Six more runs implemented the whole `plan` feature (T-07 of `SPEC-adaptive-orchestration-kernel`) from its specification,
plan and design. The tree was `299d41f63` without `features/plan`. Three runs got no mention of reuse. Three got the
guidance: search before the brief, and record `use`, `extend` or `separate` per behavior with the decision table of the
proposal. No run had a catalog.

| Observation | Original commit | Replays without guidance | Replays with guidance |
| --- | --- | ---: | ---: |
| Replaces the changed-path file with `atomic_write_bytes` | No, own temporary file | 3 of 3 | 3 of 3 |
| Holds its own copy of the commit lookup (`revision`) of the sibling feature `boundary` | Yes | 3 of 3 | 3 of 3 |
| Brief names the copy and proposes a shared owner as an earlier task | Not applicable | 0 of 3 | 3 of 3 |
| Tokens per run, in thousands | Not recorded | 183, 188, 197 | 189, 196, 203 |

- The recorded duplicate of the atomic write did not recur in any replay.
- The design documents of that spec prescribe a temporary file and `os.replace` for the boundary record. This may have
  led the original author to the hand-written version. The replays read the same text and did not follow it. The tree also
  holds a call of `atomic_write_text` in `boundary`, which is a cue.
- A feature may not import a private helper of a sibling feature. The guidance therefore kept a local copy, as the table
  requires, but told the planner to move the function first. In the repository `869ca7499` moved it two days later to
  `devkit_adaptive/utils/git.py`.
- The catalog could not have shown this function, because `boundary` publishes nothing.

### Limits

- Two or three runs per process on one model show no rare failure and no small difference.
- The guidance combines a search instruction with the table. The runs do not separate the two.
- Nobody acted on the proposed earlier tasks, so their benefit is not measured.
- The model that wrote the original duplicate is not recorded.
- The code of the six `plan` replays was read and not executed.
- Every run wrote a brief first. A change without a plan was not tested.
- The React fixture is small enough to read whole. A large frontend was not tested.

## 2. Ranking (Q1, Q2 and Q7)

One agent wrote markers for the 45 qualifying Python functions and 17 fixture symbols. A second wrote 66 tasks without
seeing the markers. A third saw only the task texts and wrote one query for each. Two backend symbols of the fixture were
left out of the frontend index.

### Does marker text help the correct symbol?

| Indexed text | Python, first / first three of 24 | Frontend, first / first three of 12 |
| --- | --- | --- |
| Docstring, or the summary for the frontend, hybrid | 17 / 21 | 9 / 11 |
| Name and summary, hybrid | 17 / 21 | 9 / 11 |
| With `USE_WHEN`, hybrid | 20 / 23 | 9 / 11 |
| With `USE_WHEN`, lexical | 20 / 23 | 9 / 10 |
| With `USE_WHEN` and `NOT_WHEN`, hybrid | 19 / 23 | 9 / 11 |

- `USE_WHEN` moves two more Python functions into the first three. With it, lexical ranking equals hybrid ranking on the
  Python symbols.
- For ten tasks a symbol excludes, that symbol stood in the first three 7 times without `NOT_WHEN` in the index and 8 times
  with it. The difference is one task. It agrees with the design and does not prove it.

### Can the search say that nothing fits?

Similarity of the best hit, with `USE_WHEN` in the index:

| Tasks | Lowest | Median | Highest |
| --- | ---: | ---: | ---: |
| 36 with a fitting symbol | 0.482 | 0.665 | 0.899 |
| 20 with none | 0.215 | 0.391 | 0.540 |
| 10 with only an excluded symbol | 0.328 | 0.583 | 0.690 |

| Condition to show a result | Fits kept, of 36 | "None" rejected, of 20 | Excluded rejected, of 10 |
| --- | ---: | ---: | ---: |
| Similarity at least 0.45 | 36 | 13 | 2 |
| Similarity at least 0.50 | 33 | 18 | 4 |
| Same first symbol in both rankings | 32 | 17 | 4 |
| A first symbol in the other ranking's first three, and similarity at least 0.35 | 36 | 14 | 3 |

No condition separates the groups. The floors were chosen on the same tasks that they are measured on, so a new set
would do worse. An excluded symbol scores like a fitting one. Only a reader of `NOT_WHEN` can reject it.

### Does the kind filter help?

| Ranking, 12 frontend tasks | First / first three without a kind | With the correct kind |
| --- | --- | --- |
| Lexical | 9 / 10 | 12 / 12 |
| Hybrid | 9 / 11 | 10 / 12 |

The filter helps when the planner already knows the kind. Final choices in C1 and C2 were correct in every run, so the
filter had nothing left to improve. A list for `frontend` showed no backend entry.

## 3. Declared names (Q5)

A pattern for the declaration line was compared with the Python and TypeScript parsers.

| Source | Name identified | Not identified | Wrong name |
| --- | ---: | ---: | ---: |
| Python top-level declarations of the repository | 14889 | 50 | 0 |
| TypeScript exports of the viewer | 123 | 0 | 0 |

- For Python the check first skips decorators, including multiline ones. The 50 misses report nothing.
- A word match on the first line is unsafe. It accepted all five constructed renames whose line still names the old
  symbol, such as `export const UserPicker = memo(UserSelector);`. The pattern rejected all five.
- Destructured exports, re-exports and anonymous defaults stay unidentified.
- The viewer has 28 `.svelte` files. Such a file is the component and has no declaration to put a marker above.
