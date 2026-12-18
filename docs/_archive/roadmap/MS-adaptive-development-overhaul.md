---
id: MS-adaptive-development-overhaul
title: Adaptive development overhaul
summary: "Let users entrust an ambitious goal to an agent that can investigate, experiment, change course and deliver a verified result. Make adaptive development and SDD available per task while preserving project defaults."
status: done
created_at: 2026-12-18
depends_on: []
---

# [MS-adaptive-development-overhaul] Adaptive development overhaul

## Goal

Let users describe an ambitious outcome even when the requirements are incomplete and the solution is
unknown. The agent takes responsibility for finding a workable approach, delivering the best result it
can verify within the agreed constraints and explaining any shortfall. Teams can choose this approach
for one task while other work in the same repository follows SDD. This advances delivery workflow
orchestration and safe parallel work in
`ARCH-01-introduction-and-goals` §1 and deterministic execution in §3.

## Exit condition

- A user can start with a rough goal. The agent establishes observable success criteria, investigates
  what it can learn independently and asks only for decisions that require the user's judgment or authority.
- Evidence from research, open-source implementations and experiments can change the plan during
  development. When independent alternatives warrant parallel trials, the agent can compare their
  results against the same criteria and carry the strongest findings into the delivered solution.
- Users can reproduce the best verified result and compare it with the original goal. If progress
  stops short, the agent preserves useful gains, identifies the remaining gap and explains which
  limits the evidence supports without silently lowering the target.
- Existing repositories keep their behavior for ordinary requests without a configuration migration.
  Projects can continue to use either approach on its own.
- With both approaches available, users can explicitly start an SDD task in a project that defaults to
  adaptive development and an adaptive task in a project that defaults to SDD. The next ordinary request
  still uses the project default.
- The Host, delegated agents and CLI agree on each task's approach through follow-ups and resumption.
  Concurrent tasks retain their separate choices, even when they use different approaches.
- Both approaches enforce shared project and document checks. SDD work retains its required approvals
  and records. Adaptive work can reach verified completion without creating SDD records.

## Non-goals

- Inferring the approach from request size or ambiguity.
- Switching approaches within a task, combining their lifecycles or requiring an adaptive task to
  pass through SDD before completion.

## Completion review

Decomposition: confirmed
Direct proposal work: confirmed
