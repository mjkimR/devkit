---
id: MS-delegated-judgment
title: Delegate more decisions to agents and improve judgment through use
summary: "Agents resolve most open choices within delegated limits. Evidence from later use shows which decisions worked, which mistakes recurred and when to widen or narrow delegation."
status: planned
created_at: 2026-12-27
depends_on: []
---

# [MS-delegated-judgment] Delegate more decisions to agents and improve judgment through use

## Goal

People can give devkit a goal, the outcomes they want to protect and the limits of the agent's authority.
Within those limits, agents decide what to prioritize, which trade-offs to make and when the result is
good enough. They improve those judgments as people use the results.

`MS-human-decisions` covers preserving human commitments and `MS-decision-discovery` covers finding and
applying them. This milestone covers choices those commitments leave open. It advances guidance delivery
and workflow orchestration in `ARCH-01-introduction-and-goals` §1 while keeping context bounded as in §2.

Let ordinary use set the pace. A repeated interruption, a costly correction or a choice that worked
especially well can justify a small change. Compare its effect on the next similar task before extending
it to other decisions. Leave the scope open until real cases show where help is needed.

## Exit condition

- Across comparable real tasks in SDD and Adaptive, agents resolve most open decisions within their
  authority without asking the user. The examples include choices about scope priorities and acceptable
  trade-offs. Where a decision exceeds a grant, conflicts with a commitment or needs information only
  the user has, the agent explains the consequence, recommends a course and continues unaffected work.
- A person can delegate a recurring class of consequential decisions with explicit limits on cost,
  risk or external effects, then narrow or withdraw that grant. A fresh agent respects the change.
  Success on an earlier task never expands authority on its own.
- For a consequential choice, a later agent can compare the expected benefit with what happened in use.
  For example, after simplifying setup, it can tell whether a newcomer completed a first task unaided
  and whether the change shifted work into troubleshooting. A passing build alone leaves that question open.
- A correction improves a later, similar decision across sessions. The agent can explain when the lesson
  applies, recognize a case where it does not and revise it when contrary evidence appears. A changed
  user preference remains distinguishable from a mistake or an unverified agent inference.
- Compared with earlier cases of similar difficulty, users make fewer avoidable decisions and agents
  repeat fewer mistakes. Compare verified goal attainment, reversals, rework and missed escalations
  alongside interruptions and the effort of collecting evidence. Fewer questions count as progress only
  when outcomes hold up and required interventions still occur. Report unknown outcomes separately.

## Non-goals

- **Scope Excluded**: Changing current approval defaults, Steering or anyone's authority through this milestone.
- **Scope Excluded**: Recording every choice or conversation, requiring a debrief after every task, or
  treating silence as confirmation that a decision worked.
- **Scope Excluded**: Prescribing a single workflow, model or learning mechanism across projects.

## Completion review

Decomposition: pending
Direct proposal work: pending
