---
id: SPEC-adaptive-experiments
title: Use experiments to redirect adaptive development
summary: Use small trials and open-source evidence to change course during implementation, preserve the strongest working result and verify it in use.
status: planned
created: 2026-12-18
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-adaptive-experiments] Use experiments to redirect adaptive development

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-experiments on 2026-12-18.
- **Preserved Materials**: `docs/materials/2026-12/20261218-adaptive-experiments`
- Target Docs Blueprint: `PROP-adaptive-experiments-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A search command can pass every test and still spend most of its time walking directories.
Repeating matcher optimizations would miss the bottleneck. The Host should be able to question
a working method, learn from an upstream regression and try a better approach during the same task.

`CAP-DLV-adaptive-development#bounded-evidence` already bounds experiments.
`CAP-DLV-adaptive-development#no-progress-diagnosis` handles repeated repair failures.
A successful run that misses the goal needs its own trigger for renewed investigation.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Use experiments to redirect adaptive development so that system capabilities are extended.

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

- How can a trial distinguish a gain from noise or skipped work? Fix the workload and rejection
  conditions first. Repeat variable comparisons within the bound and reject a missing match
  regardless of speed. An unresolved difference supports no gain claim.
- When should the Host adapt an idea, reuse code or keep the local design? Test the upstream
  mechanism against local constraints. Take on maintenance and licensing obligations only when
  the measured benefit warrants them and reuse is authorized.
- What should survive a pause? Keep the specific counterexample with the recovery facts under
  `CAP-DLV-adaptive-development#useful-recovery-facts` while it still changes the next choice.

### 3. Proposed Design & Impact

#### Planning decisions

1. Use the existing evidence and iteration guidance in `devkit-adaptive` for decisions throughout
   implementation. A clear fix goes straight to implementation and verification. A disputed
   assumption or a shortfall with a plausible next test reopens investigation immediately.
   Keep the goal and constraints fixed. Use `CAP-DLV-adaptive-development#changed-direction`
   when the proposed change would relax either.
2. Turn open-source evidence into a prediction. Inspect a relevant implementation and its tests
   or issues with public search terms. Identify the revision, mechanism, failure case and local
   difference. When a plateau has competing explanations, try reproducing an upstream regression
   with safe local inputs first. Keep the useful lesson in a local test or design choice.
   If access fails, record the gap and continue with local evidence.
3. Protect the strongest verified result before a trial can disturb it. Compare against that version
   and the original target. Count shifted costs such as index construction. Use a separate
   representative case for confirmation where feasible. Select the strongest verified result under the
   agreed criteria for actual use. Keep the verified incumbent on a tie or inconclusive comparison. A trial bound ends one test. Continue with a distinct affordable
   test that could still change the choice. See `ADR-adaptive-trial-evidence`.
4. At an existing checkpoint, tie the result and pending work to their sources in adaptive-dev
   current context. Recheck source, environment, user changes and retry conditions on resume.
   Keep only facts that still inform action. No new record, fixed trial count or research entry.

#### Worked example

A profile shows traversal dominates search time. An upstream test of nested ignore files suggests
that a child rule can restore a match. Reproduce it locally. The faster pruning candidate skips the
restored file, so keep the correct version. On resume, skip equivalent pruning unless the new
algorithm accounts for child rules. Try a different traversal technique and replay the command on
the same corpus plus a separate tree. Report the observed match sets, timings and remaining gap.
This is an illustrative scenario. Development verifies the guidance, with no search product to ship.

### 4. Lifecycle & Retirement Criteria

Demonstrate the scenarios in the blueprint through the deployed guidance and observed walkthroughs.
Preserve medium Development effort for one bundle and its existing capability and use case.
Leave goal negotiation, agent topology, task policy and standalone research outside this change.
When adjacent work lands, reconcile the shared use-case steps and append the distinct experiment
rules once. Retire the proposal through normal handoff or rejection.

