---
id: KN-parallel-reader-context
type: case
title: Estimate shared context costs per independent reader
summary: Parallel implementers need their own evidence even when the same passages appear in several assignments.
when:
- Estimating savings from narrowing task details for parallel agents.
terms:
- fan-out
- parallel implementation
- context duplication
- worker assignment
---

# [KN-parallel-reader-context] Estimate shared context costs per independent reader

Count each reader's first exposure before measuring repeated work.
Across 35 workers, merging evidence across readers would erase 157,673 tokens from the accounting.
Independent readers cannot rely on a sibling having seen a passage.

In a narrower cohort of 28 workers, a selector followed task dependencies and overlapping paths.
It initially saved 20,001 tokens. Commands from 23 workers mentioned a removed peer boundary.
Restoring all such peers left 13,040 tokens of savings, 0.85% of recorded command output.
That restoration used later commands, so a dispatcher cannot assume the same saving in advance.

Evidence: `MAT-parallel-task-evidence` | Cohort | d118cace4 | 2026-12-30 | Shared evidence counted separately per worker
Evidence: `MAT-parallel-task-evidence` | Task selection | d118cace4 | 2026-12-30 | Path mentions are a retrospective proxy
