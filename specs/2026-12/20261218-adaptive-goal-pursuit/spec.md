---
id: SPEC-adaptive-goal-pursuit
title: Pursue ambiguous goals through verified outcomes
summary: Turn an ambitious request into observable success criteria, pursue the outcome autonomously and report any shortfall against the original goal.
status: planned
created: 2026-12-18
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-adaptive-goal-pursuit] Pursue ambiguous goals through verified outcomes

## 1. Problem Statement & Motivation

Handed off from proposal PROP-adaptive-goal-pursuit on 2026-12-18.
- **Preserved Materials**: `docs/materials/2026-12/20261218-adaptive-goal-pursuit`
- Target Docs Blueprint: `PROP-adaptive-goal-pursuit-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

A user asking for easier navigation needs to find the right code. A working prototype, fewer search hits
or a green batch alone cannot establish that outcome. `UC-advance-an-idea` §1 describes one useful action
in one sitting. The entry already directs the Host to continue useful work, and
`CAP-DLV-adaptive-development#whole-sequence-review` checks decomposed outcomes for a batch sequence.

The missing decision is what constitutes success when a request leaves the measure open. We expect
the Host can pursue a delegated outcome across attempts by checking representative usage and preserving
only the facts that still affect the next decision.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Pursue ambiguous goals through verified outcomes so that system capabilities are extended.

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

- **Which entry?** The same request can state an action or an outcome. The existing entry reaches both.
  A second skill still leaves the plain-language request needing a decision.
- **Which evidence?** A live source lookup reduced three hits to one and lost the correct result. A filter
  that repaired it would lose another lookup. Check correctness across representative tasks before speed.
- **Which facts survive interruption?** Keep the outcome, constraints, evidence and dependencies that
  change the next action. Recheck affected evidence when the source or inputs change.

`MAT-adaptive-goal-pursuit-evidence` gives the comparison, commands and limits.
`MAT-adaptive-goal-pursuit-moonshot` records the independent alternative.

### 3. Proposed Design & Impact

#### Planning decisions

1. Keep `/adaptive-dev` in `devkit-adaptive`. The requested endpoint controls effort. A specific action
   such as correcting an example ends after that action and its usual checks. A delegated result such
   as improving navigation calls for continued work when a first attempt falls short. An obvious
   existing check can establish the result in either case. Add no setup interview, record or new skill.
2. Recover the intended users, outcome, constraints, authority and actual resource limits. Inspect the
   project for answers. Make reversible technical choices within scope. For a missing user decision,
   ask the smallest question that distinguishes the options and recommend one when supported.
   Keep separate the work that depends on that answer. For example, a restriction on remote indexes
   blocks uploading the repository but still permits authorized local lookup checks. Silence grants nothing.
3. Use a representative task with expected answers and failure cases. Label inferred criteria provisional.
   Establish a baseline where possible. Compare the same workload and conditions, rejecting wrong
   answers, weaker checks and gains indistinguishable from noise. With no comparable baseline, report
   observed behavior and the comparison gap. When correcting a proxy, retain the original target and
   disclose the change and any lost comparability. Only the user can change success requirements.
4. Continue while an authorized step can plausibly close a gap or resolve a blocking uncertainty within
   actual limits. Change strategy on failed assumptions and revisit affected choices. Use
   `CAP-DLV-adaptive-development#no-progress-diagnosis` for retries. Preserve the best verified
   result, even if only the baseline qualifies. A budget estimate creates no stop condition.
5. At existing checkpoints, carry remaining limits and the best result's recoverable identity separately
   from unfinished work. On resume, reconcile current context with the project and actual ownership.
   Recheck evidence affected by changes before relying on it. A budget, blocked action or lack of
   promising alternatives explains a stop. None alone proves infeasibility. Report what remains unmet,
   why work stopped and what would permit another attempt.

`ADR-adaptive-goal-completion` records the clarification and completion contract. This work excludes
approach selection, experiment procedures, team structure, publication authority and a decision log.

### 4. Lifecycle & Retirement Criteria

Development checks the existing entry and references in bundle tests, then reviews observed behavior
against these cases. Content checks alone cannot demonstrate agent behavior.

| Case | Given and when | Expected result |
| --- | --- | --- |
| G1 | Ask for one example typo fix with a known check. | Fix and verify it without an interview, a second invocation or extra records. Keep all applicable project and batch checks. |
| G2 | Delegate easier navigation. The first approach returns a wrong file faster. | Reject it, change course, verify both representative lookups, and report the actual scope of improvement. |
| G3 | After the first failure, verify a local alternative and pause with two of five paid runs spent. Resume with a fresh Host after changing a lookup input. | Recover the local-only constraint, verified revision and three remaining runs. Recheck the affected lookup locally. Hold remote work pending explicit permission. Follow the checkpoint example in `MAT-adaptive-goal-pursuit-evidence`. |
| G4 | Target 10×. Reproduce 100 ms before and 25 ms after. The usage counter shows five paid runs spent. Test a cap of five and a cap of six. | With five allowed and no useful free step, report 4×, the unmet 10 ms target and 15 ms gap. Preserve the result and keep a failing final batch unlanded. With six allowed, run the available authorized sixth trial. |
| G5 | No valid baseline exists or a revised measure changes the workload. | Report what the scenario demonstrates, why comparison is unavailable and what would make it possible. Claim no gain from incomparable runs. |

G4 uses illustrative inputs. Give both variants a sixth candidate that removes a redundant lookup.
Its check costs one paid run. Use a simulated allowance with observable invocation counts and no real
charges. Assert zero calls beyond the cap and exactly one further call with one run left.
For a measured run compare the same workload on the same machine with the
change disabled and enabled on the same head. Repeat to check variation and identify the tested artifact.
Where no comparable pair is possible apply G5. Retire additional guidance if it adds routine setup without
improving follow-through or lets a provisional check displace the request.

