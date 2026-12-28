---
title: Learn from established solutions before experimenting
summary: "Read when deciding whether a method needs an experiment in SDD or Adaptive and what still needs testing."
---

# Learn from established solutions before experimenting

Subject: adaptive-evidence
Owning area: delivery
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner extended Adaptive's preference for applicable external evidence to SDD and distinguished experiments from tests in both approaches. Community reports and academic papers can answer the question. Finding an open-source implementation is optional.

## Situation

In SDD or Adaptive, the Host or a delegate chooses a method before or during implementation.
Several agents or successive batches can spend time investigating the same question.

## Priority

Prefer a reliable, applicable external reference over an experiment that rediscovers the same answer.
Choose sources by how well they answer the question under the relevant conditions.
Rediscovery adds no value by itself. Rechecking a settled choice just for confidence wastes the owner's time and tokens.
The owner accepts the effort of finding and assessing relevant sources, with no bound stated.

## Left open

The Host chooses sources and methods and can leave a choice to a delegate. A clear change can proceed directly.
If only the local environment can answer the question, use local evidence. When sources are weak, conflicting
or unavailable, a local experiment can resolve a remaining uncertainty.
Tests still verify expected behavior even when a reference settles the method.
Requested experiments and required verification still stand.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Requiring an independent trial for every established solution or a web search for every fix crosses that line.

## Examples

- A community report reproduces the same parser failure on the installed version and identifies the option
  that fixes it. Apply the option and run a regression test on the affected input
  (`CAP-HARN-agent-guidance#reference-first`).
- The fastest batch size depends on the local workload. If existing timings leave the choice open,
  compare the relevant sizes on that workload (`CAP-HARN-agent-guidance#reference-first`).
