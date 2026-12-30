---
title: "Keep essential skills available on request"
summary: "Read when choosing how a skill in devkit-essential starts and what context it needs before use."
---

# Keep essential skills available on request

Subject: essential-skill-invocation
Owning area: distribution
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner prefers explicit user invocation wherever practical for skills in `devkit-essential` to minimize their context cost.

## Situation

A maintainer adds an essential skill or changes how a host makes it available.
People may want the skill installed even when they rarely invoke it in a given task.

## Priority

Prefer explicit user invocation for essential skills wherever practical.
Keep their context cost low on tasks that do not use them. No cost bound stated.

## Left open

No exception criteria were stated. Existing invocation requirements still apply.
A host may list an available skill without starting it.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Making implicit invocation the default across essential skills would reverse this priority.

## Examples

- Selecting `essential:skills` makes `/kit-orchestrate` available. The user chooses
  when to start it. The skill requires no preliminary bundle context load
  (`CAP-DIST-essential-bundle#skills-preset`).
- A workflow reads the shared orchestration guidance from `essential:subagents`.
  That read does not invoke the skill (`CAP-DIST-essential-bundle#subagents-preset`,
  `CAP-HARN-agent-guidance#orchestration-stance-as-base`).
