---
title: Decide what to automate and when to block work
summary: "Read when choosing between a check in code, agent review and written guidance, or deciding whether a finding should block an operation."
---

# Decide what to automate and when to block work

Subject: deterministic-checks
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: `ADR-devkit-deterministic-checks` §4 records the project owner's priorities for safeguards across devkit.

## Situation

A designer is deciding how to prevent a recurring mistake in a command, rule or agent workflow.

## Priority

Encode deterministic checks in code, including CLI commands. Block the affected operation
when a check establishes a violation. Leave contextual judgments to agent review and
recommendations to guidance. Defer speculative checks until there is a concrete need.
Maintenance and review take effort, with no bound stated.

## Left open

None stated.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Examples include relying on agent memory for a deterministic check or blocking work on a signal that needs judgment.

## Examples

- Ordinary case. A reference that requires a unique target resolves to two documents.
  Code can establish the violation and stop the affected change (`ADR-devkit-deterministic-checks` §4).
- Boundary case. Code can detect equal function bodies. An agent reviews whether the
  duplication is justified (`ADR-shared-code-discovery` §4).
