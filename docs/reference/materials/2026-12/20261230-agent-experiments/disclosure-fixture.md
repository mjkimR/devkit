---
id: MAT-disclosure-fixture
title: "Progressive disclosure on four annotated tasks"
summary: "A corrected replay of 53 source windows measures read grouping and excerpt selection under a known evidence set."
created_at: 2026-12-30
---

# [MAT-disclosure-fixture] Progressive disclosure on four annotated tasks

## Corrected comparison

At `8a9cc2767`, the four case snapshots were multi-query ranking, Knowledge retrieval, milestone ownership and lookup batching.
Use `measurements/windows.csv` to recover each path with `git show <revision>:<path>`.
Start and required ranges use one-based source lines. Include both ends of each required interval.
The 53 windows contain 2,616 marked lines. The earlier pilot omitted linked requirements and used an invalid cross-process clock.
Only corrected measurements appear in `measurements/disclosure.csv`.

| Delivery | Tokens across four cases | Reads | Median reader seconds |
|---|---:|---:|---:|
| Staged handoff, governing sources, code | 62,602 | 12 | 35.4 |
| A narrow sources with code | 48,734 | 8 | 18.6 |
| B retain neighboring structure | 45,709 | 8 | 17.8 |
| M merge selected original passages | 45,473 | 4 | 11.3 |

All arms retained every marked line. Sixteen independent readers supplied usable first-test outlines.
Each reader ran once. Wall time spans first read invocation to answer submission invocation.
Cold process timings are recorded separately. The measure excludes authoring, agent startup and actual implementation.

## Baseline limits

Grouping full windows alone used 62,476 tokens in four reads. Selection accounted for most of the 27.4% gain.
M saved only 236 tokens over B. Manual selection supplied the applicable ranges to the experiment.
The staged baseline was synthetic. No historical agent was observed taking these twelve reads.
The reader answers did not establish exhaustive understanding. Compare the recorded workflow in `MAT-handoff-observations`.
