---
id: PROP-adaptive-parallel-exploration
title: Compare competing approaches in adaptive development
summary: "Run independent trials against the same baseline, redirect effort as evidence arrives and verify the selected result before integration."
status: reviewing
created_at: 2026-12-18
target_area: capabilities/delivery/
priority: medium
size: M
planning_effort: medium
dev_effort: medium
milestone: MS-adaptive-development-overhaul
boundaries:
  owns:
    - packages/devkit-adaptive/
    - docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    - docs/usecases/delivery/UC-advance-an-idea.md
    - docs/decisions/
  excludes:
    - packages/devkit-spec/
    - packages/devkit-dist/
task_kind: feature
workflow: sdd-proposal
---

# [PROP-adaptive-parallel-exploration] Compare competing approaches in adaptive development

## 1. Background & Hypothesis

The Host coordinates work and validates the result. Roles return directly to it and cannot delegate
(`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md:15-16`).
When several solutions could meet one goal, completing every assignment may waste effort on an approach
that evidence has already ruled out. Comparing small trials early could give the Host time to pursue a
better result while reserving enough capacity to verify and deliver it.

## 2. Technical Spike Questions

Should each approach have its own lead? In `MAT-adaptive-parallel-replay`, the Host queues one local
choice when two requests arrive together. Longer briefs remove the wait. Leads match that benefit but
add a relay and another recovery step. In the one-round control there is no queue to remove.
All options select the same result under the assumed inputs, including serial execution and recovery.
These are conditional calculations. No live speedup or verification result was measured.

## 3. Proposed Design & Impact

### Planning decisions

Retain direct coordination under `ADR-adaptive-kernel-recast`. The deciding outcome is a verified result
within the same effort limit. Give a writer enough authority to follow a bounded local branch within
its original assignment. Return dependency, scope, budget and selection decisions to the Host.
Revisit leads only on evidence of repeated delays that survive longer briefs and ordering, with the
material benefit and recovery test in `MAT-adaptive-parallel-replay`.

1. Compare only when distinct hypotheses can change the choice and independent verification fits.
   Otherwise take the direct path. Freeze the starting tree, workload, environment, required checks,
   selection and tie criteria, limits and verification reserve before dispatch.
2. Start with the smallest test that could rule out each approach (`MAT-adaptive-parallel-exploration-moonshot`).
   Complete several versions only if distinguishing them requires it. Parallelize independent work on
   disjoint scopes in separate worktrees. Sequence overlapping scopes even across worktrees.
   Without isolation, preserve each result and start the next from the same verified state or defer it.
3. Use ordinary task briefs, snapshots and audits. At a blocker or stop condition, collect or confirm
   stopped writers and preserve their work before releasing ownership. Clear dropped task boundaries.
   Spend freed effort on a surviving hypothesis or a counterexample. Give changed assignments fresh
   briefs and snapshots. If goals or constraints change, seek direction before dependent work.
4. Shortlisting only allocates effort. For selection, have a fresh non-author reviewer independently
   reproduce the baseline and each finalist, using authorized outputs only. Check the actual test list,
   compatibility and a relevant failure case. Identify source and artifacts, commands, outcomes and limits.
   Exclude missing or incomparable evidence. Re-evaluate a changed base, workload or combined candidate
   on common inputs. If none qualifies, preserve the last verified result and report the gap.
5. The Host checks the exact selected work against task returns and integrates only eligible changes.
   Run the full batch tier including independent combined review. A failed combined check follows
   `CAP-DLV-adaptive-development#green-batch-landing`. Recover interruptions from actual work and
   current context before redirecting or resuming any writer.

`PADR-adaptive-trial-selection` records this comparison decision. Keep the work inside
`devkit-adaptive` guidance and tests. Scope excludes a scheduler, new role or ledger, fixed team size,
approach selection, goal setting and redesign of the individual experiment.

## 4. Lifecycle & Retirement Criteria

Exercise these cases in Development with actual source and check evidence. Label synthetic scenarios
separately. A fixture pass alone cannot verify agent behavior.

- **PE1** Given three disjoint approaches, when a scheduling race invalidates one, then stop it before
  its next probe, retain its result and redirect capacity to a cold-cache challenge.
- **PE2** Given a faster build omitting a required test, when an independent reviewer repeats the
  workload, then reject it and take only the qualifying candidate through task checks and combined
  verification. A failing batch holds landing under the existing recovery rule.
- **PE3** Given a changed base or a hybrid of two candidates, when prior evidence is offered, then
  rerun the affected comparison and check the exact result. If evaluation is unavailable or all fail,
  keep the verified baseline and name the missing evidence.
- **PE4** Given overlapping scopes or unavailable isolation, when replaying PE1–PE2, then serialize
  writers and verify equal starts. Interrupt after an uncommitted edit. Preserve ownership and dirty
  work until reconciled, reject stale results and resume from the next supported action.
- **PE5** Given one known fix, when no comparison could change the decision, then run the ordinary
  task and batch checks without a contest.
