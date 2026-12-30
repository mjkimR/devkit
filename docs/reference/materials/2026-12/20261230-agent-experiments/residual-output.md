---
id: MAT-residual-output
title: "Anatomy of residual command output"
summary: "Historical source attribution and a reversible path grouping replay separate repeated evidence from repeated formatting."
created_at: 2026-12-30
---

# [MAT-residual-output] Anatomy of residual command output

## Attribution

Start with the 839,870 residual tokens in `MAT-implementation-output` at `d118cace4`.
Use whole Git blobs, adjacent lines, distinctive individual lines, file prefixes and command signatures.
Count file listings separately from numbered hits that display content.
Assign matches to the underlying source even when retrieved by grep.
Use local context for short gaps. Splitting introduced 1,046 extra boundary tokens.
Deduct them from the largest residual blocks per command to retain the original totals.
The categories are estimates. See `measurements/summary.csv` and `measurements/breakdown.csv`.

| Category | Tokens | Repeated within a reader |
|---|---:|---:|
| handoff | 243,581 | 31,423 |
| docs | 159,914 | 1,241 |
| skill | 100,903 | 4,084 |
| code_more | 91,218 | 4,923 |
| context | 69,462 | 0 |
| git | 38,596 | 933 |
| test_more | 35,102 | 953 |
| rule | 22,058 | 4,256 |
| config | 21,253 | 26 |
| agent | 17,419 | 0 |
| files | 14,757 | 206 |
| unknown | 14,545 | 60 |
| probe | 6,469 | 65 |
| cli | 3,526 | 684 |
| checks | 1,067 | 0 |

Skill includes workflow, instruction and role text. Agent denotes the repository agent guide.
Code and test additions include fragments missed by the original three-line test.
The 28 spec context responses contributed 53,768 tokens, one response per worker.
There were 14 docs responses including a filtered result and six authoring responses.
No reader received the same context payload twice. The historical spec bundle predates the development bundle.

## Repeat signals

Match a previously observed exact line of at least 160 stripped characters or three consecutive lines totaling
at least 100 stripped characters in the same detailed category and reader. Count overlapping matches once.
This yielded 48,854 repeated tokens. Shared backlog accounted for 31,006 of 31,423 handoff repeats.
All ten backlog workers read the same plan again immediately after a combined read.
The separate whole-file test in `measurements/rereads.csv` found 16 repeats totaling 17,696 tokens.
Fourteen followed outputs of at least 10,000 tokens. That size is descriptive. The original delivery limit is unknown.
One other repeat compared managed and source copies of the same writing instructions.
Do not add the two overlapping measures.

## Filename replay

For successful read-only results without mixed checks, group consecutive numbered grep hits from the same file
within one residual category. Replace repeated path prefixes with one counted header such as
`[file example/module.py x3]`. Retain every separator, line number and matching or context line in order.
Decode and compare the entire result before counting any positive reduction.
Sum `measurements/paths.csv` over 98 records and 27 readers.
Their outputs fell from 418,728 to 383,201 tokens. The 35,527 difference represents 2.32% of all command output.
The largest reduction was 4,149 tokens on graph query project record 3, counted from zero.
Clipping a header could remove provenance. Navigation, elapsed time and model performance were not tested.
