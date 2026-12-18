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

- When do independent follow-up decisions make a single Host the bottleneck? During Planning, replay the
  same multi-round investigation with direct coordination and with a lead per approach. Simulate the
  second arrangement within current permissions. Compare decision delays, duplicated work, total effort,
  recovery after interruption and verified outcomes under the same limits. Include a one-round control.
- Can the Host obtain the same benefit by assigning longer independent trials? Retain direct coordination
  unless leads demonstrate a material gain and preserve ownership, evidence and recovery. What evidence
  would justify revisiting the decision?

## 3. Proposed Design & Impact

1. Start competing trials only when their results can change the choice. Give each a distinct hypothesis,
   common base, representative workload, constraints, stopping condition and share of the available effort.
   Reserve time for independent comparison and integration.
2. Isolate writers in separate worktrees with exclusive scopes. Sequence overlapping writes or run trials
   serially if isolation is unavailable. Keep the same comparison criteria in either case.
3. Reallocate effort when a trial exposes a blocker or a promising new direction. Collect or stop its
   workers before releasing ownership. Preserve unmerged work and the evidence behind each decision.
4. Have an evaluator independent of the authors reproduce contenders against the same baseline. For
   example, reject an apparent build speedup that omitted required tests. Recheck any combination as a
   new candidate. If none qualifies, keep the verified baseline and explain the shortfall.
5. The Host alone integrates the selected changes after task checks and verifies the combined batch before
   landing. A lead, if justified, could direct only its own bounded trials within the Host's authority.

This work excludes a general scheduler, a fixed team size, changes to development approach selection
and a redesign of individual experiments.

## 4. Lifecycle & Retirement Criteria

Planning should resolve the coordination choice with the replay evidence. Demonstrate one losing trial
stopped early, a misleading result rejected independently and the selected approach verified in the
combined tree. Repeat without parallel writers and with an interruption. A simple task should proceed
without a comparison. If the comparison adds no value, retain direct execution and record the finding.
