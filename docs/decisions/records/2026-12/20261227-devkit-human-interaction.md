---
id: ADR-devkit-human-interaction
title: Keep work understandable between human decisions
summary: "For delegated work, we reduce routine demands on people while keeping progress and decisions easy to inspect, so people can redirect work in time, accepting that the agent needs to keep the relevant context available."
status: accepted
created_at: 2026-12-27
---

# [ADR-devkit-human-interaction] Keep work understandable between human decisions

## 1. Context & Problem Statement

Even one proposal review can be demanding if the person has to reconstruct the plan.
A person who delegates the work may want to check its direction before the next approval.
Agent discretion and reliable results are the goals of `ADR-devkit-agent-autonomy` §4.
The question here is how much attention the person needs to spend to stay in control.

## 2. Decision Drivers

- Reduce interruptions and the effort of getting back up to speed.
- Let the person spot a departure from the original intent while they can still redirect the work.

## 3. Considered Options

- Ask for frequent progress confirmations. People see changes early but must follow each step.
- Rely on the final briefing. This reduces interruptions but can hide a change of direction until review.
- Keep the current direction available on demand (selected). The agent needs to keep relevant context accessible.

## 4. Decision Outcome

The project owner chose fewer routine demands on people while preserving their ability
to understand and redirect delegated work.

- A person should be able to see at a glance what the agent is doing, why, and where a decision needs attention.
- Agents can check the evolving plan against the original goal and constraints within their existing authority.
- A compact diagram is one option. Its form and whether it appears by default remain open.

This decision adds no reporting step or approval. Existing decisions about when to ask
and who may act still apply (`CAP-DLV-human-interaction` §1 and
`CAP-DLV-project-policy#decision-boundaries-and-task-intent`).

## 5. Consequences

Keeping the relevant context available takes effort. The owner set no cost bound.
An overview that requires following every agent or reading the whole proposal defeats the purpose.

## 6. Confirmation

Review only. Could a person returning midway identify the current choice, see which constraint
it affects and redirect the work without reconstructing the conversation?
