---
id: ADR-delegated-work-control
title: "Give agents freedom while keeping delegated work easy to redirect"
summary: "For delegated work, we leave methods open within existing limits and make consequential choices easy to see to protect human direction, accepting the cost of checks for missed work."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-devkit-agent-autonomy
  - ADR-devkit-human-interaction
---

# [ADR-delegated-work-control] Give agents freedom while keeping delegated work easy to redirect

## 1. Context & Problem Statement

A person can convey the intended outcome without prescribing every step. As models improve,
detailed directions can constrain useful choices. An agent can also deliver a convincing
partial result while overlooking part of the request. Human attention is also limited.
The project owner finds even a single proposal review demanding when it is the only
regular request for confirmation. The person may need to redirect the work before the next approval.

## 2. Decision Drivers

- Preserve the person's original intent through changes of agent or stage.
- Give capable agents room to decide how to work.
- Catch omissions that a single pass can miss.
- Reduce the effort people spend reviewing work.

- Reduce interruptions and the effort of getting back up to speed.
- Let the person spot a departure from the original intent while they can still redirect the work.

## 3. Considered Options

### Give agents room to work while protecting the intended result (ADR-devkit-agent-autonomy)

- Prescribe the method in detail. This makes the steps predictable but limits the agent's choices.
- Rely on the acting agent alone. This saves coordination but can leave omissions unnoticed.
- Preserve discretion and support complementary checks (selected). Coordination can add work.

### Keep work understandable between human decisions (ADR-devkit-human-interaction)

- Ask for frequent progress confirmations. People see changes early but must follow each step.
- Rely on the final briefing. This reduces interruptions but can hide a change of direction until review.
- Keep the current direction available on demand (selected). The agent needs to keep relevant context accessible.

## 4. Decision Outcome

### Agent autonomy

- The project owner chose to give agents as much freedom as the intended result, reliable delivery and existing
  commitments allow. The measures that protect quality serve that result. (ADR-devkit-agent-autonomy)
- People set the direction and communicate the outcome they care about. (ADR-devkit-agent-autonomy)
- Agents choose how to achieve it within the authority and workflow that apply. (ADR-devkit-agent-autonomy)
- The owner leaves the method open within those limits. Stages and subagents can complement one another by
  detecting missed work and checking the result against the original intent. (ADR-devkit-agent-autonomy)
- This purpose leaves SDD review requirements, Adaptive discretion under `ADR-adaptive-host-discretion` §4 and
  explicit delegation under `ADR-active-orchestrate-delegation` §4 intact. (ADR-devkit-agent-autonomy)

### Human attention

- The project owner chose fewer routine demands on people while preserving their ability to understand and
  redirect delegated work. (ADR-devkit-human-interaction)
- A person should be able to see at a glance what the agent is doing, why, and where a decision needs attention.
  (ADR-devkit-human-interaction)
- Agents can check the evolving plan against the original goal and constraints within their existing authority.
  (ADR-devkit-human-interaction)
- A compact diagram is one option. Its form and whether it appears by default remain open.
  (ADR-devkit-human-interaction)
- This decision adds no reporting step or approval. Existing decisions about when to ask and who may act still
  apply (`CAP-DLV-human-interaction` §1 and `CAP-DLV-project-policy#decision-boundaries-and-task-intent`).
  (ADR-devkit-human-interaction)

## 5. Consequences

Coordination can take extra time and effort. The owner set no new cost bound or minimum number of reviews.
A completed sequence of steps alone cannot show that the result serves the person.
How to reduce the burden of proposal review remains open. This decision changes no approval boundary.

Keeping the relevant context available takes effort. The owner set no cost bound.
An overview that requires following every agent or reading the whole proposal defeats the purpose.

## 6. Confirmation

Review only. Identify what result the person intended, what the agent can decide and
how an omitted part of the request could be noticed.

Review only. Could a person returning midway identify the current choice, see which constraint
it affects and redirect the work without reconstructing the conversation?
