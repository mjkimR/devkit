---
id: SPEC-adaptive-steering
title: Steer adaptive work and finish with the best verified result
summary: Keep adaptive work focused when the user shares ideas. Let the user steer the active task explicitly and finish with the best available result without starting more experiments.
status: in-progress
created: 2026-12-22
related_capabilities: [CAP-DLV-adaptive-development]
related_usecases: [UC-advance-an-idea]
workflow: sdd-spec-feature
---

# [SPEC-adaptive-steering] Steer adaptive work and finish with the best verified result

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-steering on 2026-12-22.
- Target Docs Blueprint: `PROP-adaptive-steering-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A user asks the Host to halve test time without losing coverage. While a writer tests parallel
execution, the user wonders about caching. Opening a cache experiment can lead to dependency
analysis and a separate invalidation project. Each experiment can finish while the original
task keeps growing.

The Host continues toward unmet outcomes under `CAP-DLV-adaptive-development#goal-pursuit`.
Each trial ends at its own limit, then the Host looks for another affordable test that could
change the choice. See `packages/devkit-adaptive/src/devkit_adaptive/bundles/adaptive_dev/bundle/skills/adaptive-dev/SKILL.md:70`
and its `references/evidence-and-iteration.md:69-75` at `109fb9b9c`.

The hypothesis is that one decision can keep both unsolicited ideas and agent discoveries
in scope. Before starting more work, the Host checks whether it serves the active goal under
the user's current instructions. The user can narrow that goal to finishing what is in hand
with `/steer converge`. The original target remains visible for comparison.

## 2. User Stories

- As a product owner in `UC-advance-an-idea`, I can think aloud while the Host keeps useful work moving.
- I can set a constraint, change priorities or ask the Host to finish what it has and report any shortfall.

## 3. Non-Goals

**Scope Excluded** covers phrase matching, depth presets, a new CLI or ledger, SDD control and automatic landing.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Select and remove the controls
- **Given** a consumer without devkit-spec
- **When** it selects, removes and reselects adaptive-dev
- **Then** both skills follow selection and project-owned context survives unchanged.

### [AC-02] Validate the task and syntax
- **Given** missing, ambiguous, completed or SDD work, or an invalid verb or argument
- **When** the user invokes `/steer`
- **Then** report the correction without starting a task, writing files or changing mode.

### [AC-03] Hear suggestions without preemption
- **Given** parallel writers
- **When** an idea, note or request for consideration arrives
- **Then** keep both running and dispose of the requested comparison once by wrap-up.

### [AC-04] Prune at each choice
- **Given** a probe whose answers cannot change the choice
- **When** the Host selects work
- **Then** skip it until material evidence changes and continue useful work for the unmet goal.

### [AC-05] Change only affected work
- **Given** independent storage and rendering work
- **When** a fact changes, a requirement binds or the user redirects storage
- **Then** recheck storage and preserve rendering and the applicable constraints.

### [AC-06] Converge with trials and pending batches
- **Given** competing trials and a later batch
- **When** convergence starts
- **Then** recover returns safely, select only verified results, launch no new experiment or planned expansion and summarize deferred ideas.

### [AC-07] Restore a partial result
- **Given** a converging task at 65 seconds against a 50-second goal
- **When** a session restores it
- **Then** retain the mode and constraints, report the 15-second gap and permit wider exploration only after explicit resume on this task.

### [AC-08] Failed checks
- **Given** an unrepaired failure during convergence and no authorized exception
- **When** no verified fallback qualifies
- **Then** preserve unfinished work and report the failure without landing or claiming success.

### [AC-09] Stop immediately
- **Given** a dirty writer
- **When** the user invokes `/steer stop`
- **Then** halt product work and preserve ownership and recovery facts without starting a finishing pass.

## 5. Agreed behavior

In ordinary work, identify the remaining gap, an observation that would change the next action
and a stopping condition before opening a line of investigation. Apply the same test to each
follow-up. Keep this reasoning local to the decision. A routine fix needs no written checklist.

Prefer the smallest distinguishing check. Before taking a detour, compare its best plausible
contribution with the remaining gap and the cost of the next direct action. For example, if
profiling limits cacheable setup to one second of a 15-second gap, try the measured 20-second
bottleneck first. Skip an investigation if all plausible answers lead to the same choice,
the target already holds, or the work only improves a separate outcome.
When an approach yields no new evidence, set it aside until a changed input, constraint or
observation makes a different result plausible. Continue other useful work toward unmet
requirements. Preserve the time and resources needed to verify the result.

### Steer the active task

Ship `/steer` with `adaptive-dev:core`. The Host applies it to one verified, active adaptive task.
It cannot start a task, change the project default or grant permission to land work.

| Input | Host response |
| --- | --- |
| An informal suggestion or `/steer note <idea>` | Keep the idea available without scheduling work or interrupting a writer. |
| `/steer consider <idea>` | Evaluate it once at the next relevant choice, or explain the deferral at wrap-up. |
| `/steer require <constraint>` | Keep the constraint for this task. Recheck affected work before relying on it. |
| `/steer redirect <direction>` | Revise the stated priority or goal and replan affected assignments. Preserve independent work. |
| `/steer converge` | Freeze expansion and finish the result already in hand. |
| `/steer resume` | Leave convergence on this active task. Reassess the next step under all remaining constraints. |
| `/steer stop` | Halt product work immediately and preserve interrupted work for recovery. Skip the finishing pass. |

Answer questions and honor direct instructions and factual corrections as usual. A correction
invalidates only evidence that depends on the wrong fact. Avoid phrase lists, sentiment scoring
and inferred mode changes. A one-off opinion never changes how later messages are handled.

### Finish without expanding scope

1. On convergence, identify the available results and the checks needed to retain one. Stop
   exploratory dispatch, including unstarted batches. Collect or stop active trials safely.
   Preserve each writer's ownership until its return has been checked and its work secured.
2. Select among existing results under the agreed criteria. Keep independent comparison for
   competing finalists. Fall back to the last verified result if none qualifies.
3. Admit only work whose omission would prevent safe retention, integration, required documentation,
   verification or an accurate handoff. Allow bounded repairs for those purposes. If finishing
   requires a fresh design or experiment, preserve the verified fallback and report the blocker.
4. Leave a short follow-up note for deferred ideas in the closing report. At a normal checkpoint,
   keep resume-relevant items under `Open questions and limitations`. Do no research, estimation,
   ticket creation or scheduling for those notes.
5. Report what passed, what remains unverified and how far the result falls short of the original
   goal. A successful finishing pass can deliver a partial result. A failed required check still
   blocks ordinary landing and leaves the task recoverable.

Keep convergence in `In flight` with the unfinished task at existing checkpoints. Restoring a
session preserves it. Only `/steer resume` lifts it while the task remains active. A requirement
that needs new exploration blocks the affected result until the user resolves the conflict.
A redirect alone never silently lifts convergence. Clear task-specific state on completion.

For example, a verified reduction from 100 seconds to 65 seconds leaves 15 seconds to the
50-second target. On convergence, finish verification of the 65-second version and mention
caching in one line. Report the shortfall even if all checks pass.
