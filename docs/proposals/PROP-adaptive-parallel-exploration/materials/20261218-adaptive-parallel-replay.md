---
id: MAT-adaptive-parallel-replay
title: Replay of competing build improvements
created_at: 2026-12-18
---

# [MAT-adaptive-parallel-replay] Replay of competing build improvements

## Observed boundaries

At `d5ab2e2b32fb1b3f83b084d2fc805a90e3f64515`, the scout found that
`packages/devkit-adaptive/src/devkit_adaptive/features/boundary/usecases/snapshot.py:45–52`
records HEAD, worktree, scope, commit authority and existing dirt. The changes use case reads
that task base (`packages/devkit-adaptive/src/devkit_adaptive/features/boundary/usecases/changes.py:19–30`).
Equal HEADs alone cannot establish equal inputs. The Host checks the actual starting state and workload.
`CAP-DLV-adaptive-development#hub-only-collaboration` and `ADR-adaptive-kernel-recast` exclude native
leads. The following paper replay grants no permissions. It measures no real latency, cost or product outcome.

## Inputs and method

Assume build R runs required checks X and Y on a clean build and an incremental rebuild after a dependency
change. Keep identical outputs, compatibility and coverage on both. Prefer a reproducible time reduction
on both over R. Assume only C achieves it. Hold hardware, cache preparation, input versions, run order
and comparison procedure constant. Use separate worktrees from R with disjoint scopes.

- A changes scheduling. A1 finds a possible race. A2 confirms an incorrect clean output, so stop before
  a third probe and use the spared capacity to challenge C with a cold cache.
- B changes test selection. B1 claims the fastest result and returns. Independent comparison finds Y
  missing. Exclude B even if its scoped checks passed.
- C changes caching. C1 identifies a cache miss. C2 adjusts the key. C3 tests invalidation on the changed
  dependency. Assume the independent cold-cache challenge passes.

The one-round control gives each worker its terminal result in one probe, with no intermediate choice.
For the full replay, A1, C1 and C2 each need a choice to continue inside the same brief. All other
decisions, including redirecting capacity, belong to the Host. Each probe and each choice costs one
abstract unit of effort and one tick on its lane. The Host serves simultaneous requests in A, B, C
order. In longer assignments, the writer applies the same preauthorized branch locally. In the lead
model each lead makes that choice locally for its worker. Charge one extra concurrent tick per lead
to relay its brief, with free returns to favor leads. Common setup is excluded.

Assume at most seven active participants including the Host. Reserve five units for task validation,
independent reproduction, the extra challenge, Host integration and batch verification (including separate
independent review), one unit per phase. Check every writing task on return, including A and B, while
its boundary remains available. Charge all task validations together as one tick by pausing the trial
clock during checks and adding their cost to the totals. The other four phases follow the trials.
These aggregate weights are arbitrary and identical across options. Limit total effort to 20 units including recovery, with no wall-clock cutoff.
Count a duplicate as repeating an unchanged exploratory probe without an independent check purpose.

## Event trace and arithmetic

Start at tick zero. With direct short assignments the first probes end at 1. The Host handles A from
1 to 2 and C from 2 to 3. A2 ends at 3. C2 ends at 4, its decision at 5 and C3 at 6.
With longer briefs the A and C decisions both end at 2. A2 and C2 end at 3, then C decides
and finishes at 5. Leads run that same sequence after the initial relay, finishing at 6.

| Replay | Wait before local decisions, summed | Last trial + verification ticks | Total effort | Duplicate probes | Model outcome |
| --- | ---: | ---: | ---: | ---: | --- |
| Control, direct short or long | 0 | 1 + 5 | 3 + 5 = 8 | 0 | C |
| Control, leads | 0 | 2 + 5 | 3 + 3 + 5 = 11 | 0 | C |
| Full, direct short | 1 | 6 + 5 | 6 + 3 + 5 = 14 | 0 | C |
| Full, direct long | 0 | 5 + 5 | 6 + 3 + 5 = 14 | 0 | C |
| Full, leads | 0 | 6 + 5 | 6 + 3 + 3 + 5 = 17 | 0 | C |

Interrupt after C2 with that worktree dirty and before its next decision. Assume all completed probes
are recoverable. In both direct runs spend one unit to collect or confirm stopped owners and one to
reconcile R, snapshots, dirty C2, rejected work and next action. Resume at the pending decision.
Leads add a unit to reconcile parent and child reports. Totals become 16, 16 and 20 respectively,
with two, two and three ticks added. C still qualifies under the fixture. With an unreachable writer or
unverifiable source, keep ownership and pause the affected trial instead of assuming recovery.

With one writer slot, run A, B, C in order from clean R, retaining prior results separately. Both direct
variants take 6 + 3 + 5 = 14 ticks. Serial lead relays add three. No decision queues form. All give the
same conditional result. If R cannot be reconstructed safely, exclude contaminated comparisons.

## Decision limits

Even with free relays, leads only tie longer direct assignments here. Reversing the first queue order
also removes the critical delay because A finishes before C. If a choice needs external input or a new
boundary, neither longer briefs nor hypothetical local leads can bypass Host authority. The fixture
does not model useful overlap between local coordination and further independent work within a trial.

Revisit leads if observed investigations show repeated queues for genuinely local follow-ups that longer
briefs and ordering cannot remove. Replay those traces under equal budgets. Require a verified result
where direct coordination misses the bound, or enough saved effort for another decisive check, without
losing independent evaluation, direct fallback, owner accounting or interruption recovery. Compare
the one-round overhead too. Only then consider superseding the existing decision.
