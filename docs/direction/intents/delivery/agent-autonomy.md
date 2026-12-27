---
title: Preserve the intended result while giving agents discretion
summary: "Read when deciding how development stages or subagents help catch omissions while preserving the agent's freedom to choose a method."
---

# Preserve the intended result while giving agents discretion

Subject: agent-autonomy
Owning area: delivery
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-delegated-work-control` §4 records the project owner's aim for autonomy and quality checks.

## Situation

A designer is deciding how much of an agent's work to prescribe and where another stage or agent could catch an omission.

## Priority

Give agents as much discretion as possible while preserving the person's intent and a reliable result.
Complementary checks can cost time and effort, with no bound stated.

## Left open

Agents can choose methods within the applicable workflow. How to make proposal review easier
for people remains open. Existing approval requirements still apply.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Requiring the person to prescribe every implementation step would remove that discretion.

## Examples

- Ordinary case. A reviewer notices that a requested export omits one field even though the implementation
  passes its tests. The implementer chooses how to fix it (`ADR-delegated-work-control` §4).
- Boundary case. The value of a second perspective alone does not require a separate reviewer for every
  Adaptive fix (`CAP-DLV-adaptive-development#host-discretion`).
