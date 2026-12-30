---
id: MAT-parallel-task-evidence
title: "Task-specific evidence for parallel implementers"
summary: "A replay of 28 overlapping workers compares peer task selection and the risk of omitting indirect acceptance clauses."
created_at: 2026-12-30
---

# [MAT-parallel-task-evidence] Task-specific evidence for parallel implementers

## Cohort

At `d118cace4`, start with the five units in `measurements/workers.csv` from `MAT-handoff-observations`.
The 35 children had 757 command records. Counting first matches separately for each reader yielded 184,191 tokens across all 35 readers.
Counting them once per unit leaves 26,518. The 157,673 difference measures shared context across isolated readers.
Exclude six workers without individual task mappings and one refresh CLI worker without overlapping command intervals.
The remaining 28 workers formed six groups in four units. Their 604 command outputs totaled 1,531,238 tokens.
See `measurements/fanout-inventory.csv`. Concurrency means overlapping first-to-last command windows.

## Task selection

Match each first complete task file to Git. Backlog tasks 5–10 used `421fc440a`. Graph query tasks 3–7 used `01f504300`.
The other readers used the initial revisions in the inventory. Replace only that occurrence and retokenize the mixed response.
Keep the entire spec, plan, blueprint, task titles, preceding handoffs and global checks.
Keep the assigned task, prerequisites and relevant overlapping scopes.
Sum `measurements/fanout-exact.csv` across readers. The task texts totaled 46,950 tokens.
Their first mixed responses totaled 219,073.

| Selection | Tokens saved | After restoring mentioned peers |
|---|---:|---:|
| A retain every peer boundary | 6,925 | 4,303 |
| B protect every overlapping pair | 16,270 | 10,054 |
| M follow dependencies and path overlaps transitively from this task | 20,001 | 13,040 |

M removed a peer boundary mentioned in a later or earlier command for 23 readers.
The guard restores a peer block when a path longer than 24 characters appears literally in that reader's commands.
It uses hindsight. With restoration the median saving was 429 tokens and the total saving was 0.85% of command output.
No calls disappeared. Dynamic paths and incidental mentions limit this diagnostic.

## Indirect clauses

The separate matched-line test in `measurements/fanout-scores.csv` uses 174,119 distinct source tokens counted per reader.
The three conservative arms passed the required-source checks. The diagnostic n selected only directly linked acceptance clauses.
It missed at least one clause from the prerequisite and manually identified indirect set for 26 of 28 tasks.
Backlog task 10 omitted clause 7 on retaining history except live feedback.
Refresh task 2 omitted clause 5 on bypassing cache access during independent checks.
An omitted passage can be repeated elsewhere. This test did not measure defects in the original implementations.
