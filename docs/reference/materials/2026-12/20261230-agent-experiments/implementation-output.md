---
id: MAT-implementation-output
title: "Source, test and verification output replay"
summary: "Exact repeated Python spans and test headers were replaced with references in recorded outputs for 28 independent readers."
created_at: 2026-12-30
---

# [MAT-implementation-output] Source, test and verification output replay

## Scope and matching

Use the `d118cace4` cohort in `MAT-parallel-task-evidence`. Match three consecutive Python lines
with at least 40 characters across the stripped lines to a unique file in the historical revisions.
Strip grep prefixes only for identification. Source accounted for 503,519 tokens and tests for 160,630.
Checks accounted for 27,219 including 4,610 attributed within mixed commands. The residual was 839,870.
The raw model deliveries were unavailable. Each command output was tokenized with o200k_base.

## Retained references

In `measurements/code.csv`, group by arm before summing. Empty counts denote zero.
Replace identical successful same-path spans of at least three lines and 100 characters with a direct reference
to a literal response and original line range. Require exact expansion in order for every command.
A within-response index saved 1,818 tokens. B with three preceding responses saved 28,794.
M with full reader history saved 49,353 across 23 workers, including 39,041 in shared backlog alone.
All arms preserved all 604 outputs after decoding. No tests were removed or rerun in this replay.
Excluding mixed commands and requiring source and destination to fit in 8,000 output tokens reduced M savings to 3,701.
The same filter at 32,000 yielded 35,295. Those budgets exclude all other context.
Deletion or clipping invalidates a pointer created before delivery.

## Verification and implementation check

Of 83 standalone checks, 14 nonzero exits contributed 13,757 tokens.
Fifteen zero exits included a warning, an error or a formatting finding.
In adoption command 34, counted from zero, a type error appeared despite final shell success.
Reversible dot and border encoding saved nothing. Referencing 12 duplicate pytest environment headers saved 1,225 tokens.
The latter diagnostic kept test identities, counts and findings.

Two fresh readers independently implemented three small functions from repeated excerpts or their referenced equivalents.
Both passed 96 workspace status cases, 16 canonical ordering cases and 15 summary policy cases.
The exercise did not reproduce the full 28 assignments or establish equivalent production quality.
