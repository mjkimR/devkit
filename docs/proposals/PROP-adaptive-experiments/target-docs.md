---
id: PROP-adaptive-experiments-target
title: Target Living Spec Structure for PROP-adaptive-experiments
status: draft
proposal: PROP-adaptive-experiments
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] PROP-adaptive-experiments: Target Living Spec Structure for Use experiments to redirect adaptive development

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-DLV-adaptive-development`

Append these rule drafts. Keep `CAP-DLV-adaptive-development#bounded-evidence` for the question,
write boundary and stop condition. The existing recovery and verification rules remain in force.

1. **Upstream investigation**: WHEN uncertainty could change the implementation method, the Host
   SHOULD seek relevant open-source implementations, tests or issues within available authority.
2. **Local prediction**: WHEN applying upstream evidence, the Host SHOULD derive a locally testable
   prediction from the mechanism, its source revision and the differences in operating conditions.
3. **Reuse eligibility**: WHEN selecting third-party code or a dependency, the Host MUST exclude reuse
   until provenance, applicable licence obligations, compatibility and maintenance costs are checked
   and the intended use is authorized.
4. **Trial selection**: WHEN observation alone cannot settle the choice, the Host SHOULD choose the
   cheapest authorized trial with an outcome that could change the next action.
5. **Recoverable result**: WHEN a trial could disturb a verified result, the Host MUST preserve a
   recoverable version of the strongest verified result before that trial.
6. **Comparable gains**: WHEN claiming an improvement, the Host MUST support it with a comparison on
   equivalent representative inputs and conditions that satisfies the agreed constraints and
   distinguishes the gain from variation, skipped work and displaced costs.
7. **Trial limit**: WHEN a trial reaches its stop condition, the Host MUST end that trial.
8. **Method revision**: WHEN evidence contradicts an assumption or a working result falls short,
   the Host SHOULD revisit the method through a distinct investigation or trial that could change
   the choice within remaining authority and resources.
9. **Candidate selection**: WHEN choosing a result for use, the Host MUST retain the strongest
   verified candidate under the agreed criteria, keeping the eligible incumbent on a tie or
   inconclusive comparison.
10. **Retained result check**: WHEN no further affordable trial could change the choice or the target
   is met, the Host MUST exercise the retained result through representative use or identify what
   prevented verification and which part of the goal remains unverified.

## 2. Use Cases Plan (docs/usecases/)

In `UC-advance-an-idea`, keep step 4 for selecting the next action. Extend step 5 to allow a bounded
implementation action to revisit step 4 after a trial. Step 6 checks the retained version. A failure
of retained behavior still follows the repair extension. Add these scenarios to Example Mapping.

| Covers | Given | When | Then |
| --- | --- | --- | --- |
| E1 · 4–6 | Correct but slow search | Profiling points to traversal and an upstream test shows a nested exception | Predict and reproduce the local case, reject faster pruning that drops a match and verify a correct alternative via the search command. |
| E2 · 4–5 | Upstream unavailable or permission unclear | A local comparison is possible | Identify the missing evidence, avoid unauthorized reuse and run the local comparison. |
| E3 · 5–6 | Timing ranges overlap or setup costs move outside the timer | The trial reaches its bound | Claim no gain, keep the verified version and take a distinct useful test if affordable. |
| E3b · 5–6 | Two correct candidates beat the original baseline but the second is slower than the first | The Host selects the result for use | Run the first candidate and provide instructions that reproduce it. A tie also keeps the first. |
| E4 · 3–5 | The nested exception still matters on resume | Source and environment are checked | Skip the disproved approach while conditions hold. Reopen it when a changed implementation addresses the counterexample and repeat the check. |
| E5 · 6–7 | No useful trial fits remaining resources | Usage is blocked or the best result misses the goal | Identify the actual retained version if any, observed result, blocker or gap and evidence needed to continue. |
| E6 · 4–6 | A clear label correction | The intended text and location are known | Apply and verify it directly without a trial or research detour. |

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

Promote `PADR-adaptive-trial-evidence` at handoff and update its draft traces when the rules land.
Keep the project-owned current context and explicit research entry in
`ADR-adaptive-development-and-research`. The guidance changes no package or feature dependency
(`ARCH-05-1-containers`, `ARCH-05-2-components`) or deployment output (`ARCH-07-deployment`).

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Extend the existing `references/evidence-and-iteration.md` in the adaptive development skill.
Use `CAP-DLV-adaptive-development#useful-recovery-facts` for applicable failures and
`CAP-DLV-adaptive-development#useful-alternatives` for surviving choices.
Keep the current context headings and task and batch checks. Add no service, CLI, schema or feature edge.

Check that the installed entry routes to the guidance in the adaptive bundle integration tests.
Walk through E1–E6 with the deployed skill. Tie the invoked entry, source revision, actual actions
and outcomes to the scenario. For E1 compare the full expected match set before timing and exercise
the retained command. For E3b check that the executed source and rerun instructions both identify
the first candidate. For E4 resume from current facts without the earlier conversation.
Keep synthetic inputs distinct from observed behavior. Label unavailable execution unverified.

## 5. System Before & After Comparison (Before & After)

A repair can change strategy after repeated failures under
`CAP-DLV-adaptive-development#no-progress-diagnosis`. A successful run below target would also
trigger investigation under the **Method revision** draft, even before any repair failure.

## 6. Formal Responsibility Impact and Maintenance

Source snapshot `e70ed145874c54c24132b2623e8e02bf220353a3`.

| Responsibility | Source and statement owner | Impact and verification |
| --- | --- | --- |
| Domain | `CAP-DLV-adaptive-development#iteration-scope` | No change to the goal, authority or identity of a trial. E1 keeps the original match criteria. |
| Design | `CAP-DLV-adaptive-development` owns the behavioral rules. Its evidence reference holds the method. | No persisted comparison format or shared algorithm. Verify E1–E3 in the entry and its reference. |
| Operations | `CAP-DLV-adaptive-development#batch-recovery` and `CAP-DLV-adaptive-development#truthful-verification` | No new recovery actor or runtime failure route. Check resumption and unavailable usage with E4–E5. |
