---
id: SPEC-adaptive-parallel-exploration
title: Compare competing approaches in adaptive development
summary: Run independent trials against the same baseline, redirect effort as evidence arrives and verify the selected result before integration.
status: planned
created: 2026-12-18
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-adaptive-parallel-exploration] Compare competing approaches in adaptive development

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-parallel-exploration on 2026-12-18.
- **Preserved Materials**: `docs/materials/2026-12/20261218-adaptive-parallel-exploration`
- Target Docs Blueprint: `PROP-adaptive-parallel-exploration-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

The Host coordinates work and validates the result. Roles return directly to it and cannot delegate
(`packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md:15-16`).
When several solutions could meet one goal, completing every assignment may waste effort on an approach
that evidence has already ruled out. Comparing small trials early could give the Host time to pursue a
better result while reserving enough capacity to verify and deliver it.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Compare competing approaches in adaptive development so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

Should each approach have its own lead? In `MAT-adaptive-parallel-replay`, the Host queues one local
choice when two requests arrive together. Longer briefs remove the wait. Leads match that benefit but
add a relay and another recovery step. In the one-round control there is no queue to remove.
All options select the same result under the assumed inputs, including serial execution and recovery.
These are conditional calculations. No live speedup or verification result was measured.

### 3. Proposed Design & Impact

#### Planning decisions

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
3. At every writing-task return, including a loser, audit paths and run the full task tier while its
   boundary and checkout are available. Route failures through bounded repair. Confirm all writers
   stopped or returned and preserve their work before releasing ownership. For overlapping scopes,
   retain the checked candidate as a reproducible artifact with base, exact contents and check evidence.
   Drop that exploratory assignment from the batch and clear its boundary. Register the next assignment
   from the verified start and check for overlap before dispatch. Never clear active or uncertain ownership.
   Redirect freed effort to a survivor or counterexample under a fresh brief and snapshot.
   If goals or constraints change, seek direction before dependent work.
4. Shortlisting only allocates effort. For selection, have a fresh non-author reviewer independently
   reproduce the baseline and each finalist, using authorized outputs only. Check the actual test list,
   compatibility and a relevant failure case. Identify source and artifacts, commands, outcomes and limits.
   Exclude missing or incomparable evidence. Re-evaluate a changed base, workload or combined candidate
   on common inputs. If none qualifies, preserve the last verified result and report the gap.
5. Select the strongest qualifying result by the declared criteria. Keep the incumbent on an unresolved
   tie. If a preserved artifact wins after its assignment was dropped, use a fresh bounded task to apply
   it from the verified start. Repeat the task tier, match its contents to the reviewed artifact and
   refresh independent evidence for the exact version before the Host integrates only the selected work.
   Run the full batch tier including independent combined review. A failed combined check follows
   `CAP-DLV-adaptive-development#green-batch-landing`. Recover interruptions from actual work and
   current context before redirecting or resuming any writer.

`ADR-adaptive-trial-selection` records this comparison decision. Keep the work inside
`devkit-adaptive` guidance and tests. Scope excludes a scheduler, new role or ledger, fixed team size,
approach selection, goal setting and redesign of the individual experiment.

### 4. Lifecycle & Retirement Criteria

Exercise these cases in Development with actual source and check evidence. Label synthetic scenarios
separately. A fixture pass alone cannot verify agent behavior.

- **PE1** Given three disjoint approaches, when a scheduling race invalidates one, then stop it before
  its next probe, retain its result and redirect capacity to a cold-cache challenge.
- **PE2** Given a faster build omitting a required test, when writers return, then check every task
  before dropping any corresponding boundary. Show the independent reviewer detecting the missing
  test even after passing scoped checks. Only the qualifying result enters combined verification.
  A failing batch holds landing under the existing recovery rule.
- **PE3** Given a changed base or a hybrid of two candidates, when prior evidence is offered, then
  rerun the affected comparison and check the exact result. If evaluation is unavailable or all fail,
  keep the verified baseline and name the missing evidence.
- **PE4** Given overlapping scopes or unavailable isolation, when replaying PE1–PE2, then serialize
  writers and verify equal starts. Interrupt after an uncommitted edit. Preserve ownership and dirty
  work until reconciled, reject stale results and resume from the next supported action.
  In a separate same-path case, have the first of two eligible candidates win. Verify the first
  assignment's checks and artifact precede boundary clearance, the next boundary check reports no
  overlap, and a fresh application reproduces the winning contents and passes both verification steps.
- **PE5** Given one known fix, when no comparison could change the decision, then run the ordinary
  task and batch checks without a contest.

