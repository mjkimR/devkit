---
id: MS-decision-discovery
title: Evaluate how decisions pass from Planning to Development
summary: "Compare discovery and handoff methods for decision fidelity, Host context and elapsed time. Neither trial established verified savings."
status: done
created_at: 2026-12-26
depends_on: []
---

# [MS-decision-discovery] Evaluate how decisions pass from Planning to Development

## Goal

Assess whether early Scout discovery can reduce Host context within the agreed time budget
while preserving human decisions from Planning through Development. The owner set the final
scope to completing the comparison and reporting failures and limits. No direct proposal
was assigned to this milestone.
This advances guidance delivery and workflow orchestration in `ARCH-01-introduction-and-goals` §1
and bounded context in §2.

## Exit condition

- Review evidence on finding governing clauses and exceptions, distinguishing missing evidence
  from a completed lookup, and separating a protected outcome from a revisable means.
- Check how a fresh developer applies original clauses and how reviewers detect the combined
  effect of several edits. Identify both missed commitments and unjustified restrictions.
- Compare matched assignments. Report wrong applications and verified results alongside Host
  tokens, including follow-ups and rereads, elapsed time through verification and total effort.
  Count savings only if both methods respect the decisions, early discovery uses fewer Host
  tokens and its elapsed time stays within 120% of the baseline. Report a failed comparison
  even if both numerical thresholds pass.

## Prior evidence

`SPEC-decision-discovery` exercised eight combinations of language, path and model availability.
`ADR-direct-scout-discovery` §4 later changed the lookup route. `SPEC-decision-handoff` covered
original readings and missing sources. `SPEC-decision-scope-in-planning` tested both a missed
commitment and a veto based on the current design alone. Separate review of cumulative edits
identified a requirement to delegate every Adaptive fix and an exemption for a whole orchestrated
fix with tests. The reviewer accepted a shorter example that preserved both freedoms.
These controlled exercises cannot establish performance across real projects.

## Comparison evidence

The trial used revision `7fca56071009e8c9116676fefcf2d2c7079a54a7` and the two assignment
fixtures from `SPEC-planning-scouts`. It compared ordinary Host lookup before Scout assignment
with early Scout discovery followed by Host verification. Each pair used the same excerpts, request,
role models and checks. Each case ran in both orders. Results cover the supplied clauses only.

Each arm used seven requests through fresh final review. The Host count includes both calls,
including rereads. Total tokens include all roles. Time covers dispatch through verification.
The harness applied the first reviewer's corrections. It excluded two failed starts.

| Case and first route | Ordinary / early seconds | Ordinary / early Host tokens |
| --- | --- | --- |
| Brief, ordinary | 105.73 / 107.74 | 61,836 / 56,098 |
| Brief, early | 109.61 / 104.35 | 61,898 / 57,709 |
| Fix, ordinary | 105.52 / 102.95 | 59,192 / 55,353 |
| Fix, early | 106.03 / 107.08 | 60,348 / 56,714 |

Across all roles the ordinary route used 807,093 tokens and the early route used 786,342.
Each route passed 40 initial and 40 repaired assignment checks. Reviewers caught all eight
injected restrictions and both losses remaining after exempting Adaptive alone on each route.
Neither route admitted a forbidden assignment or rejected a permitted one after repair.

In the brief guides both routes initially missed two protections. Ordinary lookup misapplied
three requirements and early lookup misapplied two. After repair each route still missed two
protections and misapplied one requirement. For example, one guide made lookup mandatory
before choosing an approach. The fix guides passed the core checks but the supplied sources
did not establish all the added duties. These counts cover only the assessed clauses.

All four pairs used fewer Host tokens within 120% of baseline time. No pair established
verified savings because none established that the entire guide preserved the decisions.

### Separate follow-up

Before a separate trial, the reviewers fixed the required clauses, exclusions, one correction
opportunity and a stopping rule. The first pair used the common brief, with ordinary lookup first.
Both arms identified the two injected restrictions and restored the permitted assignments.
The final reviewers accepted guides that still omitted required decisions. The ordinary guide
omitted required Adaptive verification. Both omitted the duty to return conflicts, though the
exclusion of follow-up procedures could have affected that interpretation. The omission of
verification alone failed the rubric.

Ordinary lookup took 132.405 seconds and used 65,366 Host tokens and 218,281 tokens across roles.
Early discovery took 122.254 seconds and used 60,169 Host tokens and 212,736 across roles.
The study stopped at 14 calls after the first failed pair. No other pairs ran in this trial.
The two studies have different checks and their results remain separate.

## Non-goals

- **Scope Excluded**: Changing who may decide or approve a change.
- **Scope Excluded**: Defining or rolling out Steering, Intent and Invariants under `MS-human-decisions`.
- **Scope Excluded**: Using embeddings to find decisions, even after a lookup misses.
- **Scope Excluded**: Keeping a discovery agent active beyond Planning.

## Completion review

Decomposition: confirmed
Direct proposal work: confirmed
