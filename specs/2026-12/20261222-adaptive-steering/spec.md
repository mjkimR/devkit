---
id: SPEC-adaptive-steering
title: Steer adaptive work and finish with the best verified result
summary: Keep adaptive work focused when the user shares ideas. Let the user steer the active task explicitly and finish with the best available result without starting more experiments.
status: planned
created: 2026-12-22
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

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

- **US-1**: As a developer/agent, I want to implement Steer adaptive work and finish with the best verified result so that system capabilities are extended.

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

- **Q1.** Can the Host distinguish a valuable deeper investigation from an interesting detour?
  Replay the same cache suggestion with and without evidence that repeated setup dominates runtime.
  Check which observation would change the next choice.
- **Q2.** Can the Host finish safely when convergence arrives during competing writes or between
  batches? Trace the retained result, assignment ownership, outstanding checks and deferred work
  through an interruption. Check for an unintended dispatch on return.
- **Q3.** Can a second session recover the active mode from ordinary task evidence and the existing
  checkpoint? Consider a CLI only if a reproducible failure needs a machine check that the Host
  and existing context checks cannot supply.

### 3. Proposed Design & Impact

#### Choose the next action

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

#### Steer the active task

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

#### Finish without expanding scope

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

#### Non-goals

Exclude automatic natural-language mapping, exploration presets, fixed recursion limits,
a feedback backlog and cross-workflow controls. Start with skill guidance and existing context
sections. The initial change requires no CLI, extension schema or persistent event log.

### 4. Lifecycle & Retirement Criteria

Keep this as one draft because the same next-action decision governs suggestions, investigations
and convergence. Verify the transitions together against the scenarios in `target-docs.md`.
On acceptance, hand the agreed behavior to one feature spec. On rejection, retire the draft
through the Backlog procedure. No selection, runtime or project setting changes at draft time.

