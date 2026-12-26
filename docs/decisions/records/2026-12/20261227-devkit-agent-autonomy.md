---
id: ADR-devkit-agent-autonomy
title: Give agents room to work while protecting the intended result
summary: "For increasingly capable agents, we leave methods open within existing limits and support complementary checks, to preserve the person's intent and catch omissions, accepting coordination where it helps."
status: accepted
created_at: 2026-12-27
---

# [ADR-devkit-agent-autonomy] Give agents room to work while protecting the intended result

## 1. Context & Problem Statement

A person can convey the intended outcome without prescribing every step. As models improve,
detailed directions can constrain useful choices. An agent can also deliver a convincing
partial result while overlooking part of the request. Human attention is also limited.
The project owner finds even a single proposal review demanding when it is the only
regular request for confirmation.

## 2. Decision Drivers

- Preserve the person's original intent through changes of agent or stage.
- Give capable agents room to decide how to work.
- Catch omissions that a single pass can miss.
- Reduce the effort people spend reviewing work.

## 3. Considered Options

- Prescribe the method in detail. This makes the steps predictable but limits the agent's choices.
- Rely on the acting agent alone. This saves coordination but can leave omissions unnoticed.
- Preserve discretion and support complementary checks (selected). Coordination can add work.

## 4. Decision Outcome

The project owner chose to give agents as much freedom as the intended result,
reliable delivery and existing commitments allow. The measures that protect quality serve that result.

- People set the direction and communicate the outcome they care about.
- Agents choose how to achieve it within the authority and workflow that apply.
- The owner leaves the method open within those limits. Stages and subagents can complement one another by detecting missed work and checking the result against the original intent.

This purpose leaves SDD review requirements, Adaptive discretion under `ADR-adaptive-host-discretion` §4
and explicit delegation under `ADR-active-orchestrate-delegation` §4 intact.

## 5. Consequences

Coordination can take extra time and effort. The owner set no new cost bound or minimum number of reviews.
A completed sequence of steps alone cannot show that the result serves the person.
How to reduce the burden of proposal review remains open. This decision changes no approval boundary.

## 6. Confirmation

Review only. Identify what result the person intended, what the agent can decide and
how an omitted part of the request could be noticed.
