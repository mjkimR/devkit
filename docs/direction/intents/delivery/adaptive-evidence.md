---
title: Learn from established solutions before experimenting
summary: Read when choosing between an external reference, a local trial and another check in Adaptive work.
---

# Learn from established solutions before experimenting

Subject: adaptive-evidence
Owning area: delivery
Scope: adaptive
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner chose to prioritize external evidence suited to the question in Adaptive work, including community reports and academic papers. Finding an open-source implementation is optional. Local experiments can settle remaining questions.

## Situation

The Host or a delegate chooses how to resolve an uncertain method. Large tasks can multiply the cost
when agents or successive batches investigate the same question.

## Priority

Prefer a reliable, applicable external reference over an experiment that rediscovers the same answer.
Choose sources by how well they answer the question under the relevant conditions.
Rediscovery adds no value by itself. Rechecking a settled choice just for confidence wastes the owner's time and tokens.
The owner accepts the effort of finding and assessing relevant sources, with no bound stated.

## Left open

The Host chooses sources and methods. A clear change can proceed directly.
If sources are weak, conflicting or unavailable, or only the local environment can answer the question,
the agent can use local evidence. Requested experiments and required verification still stand.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Requiring an independent trial for every established solution or a web search for every fix crosses that line.

## Examples

- A community report reproduces the same parser failure on the installed version and identifies the option
  that fixes it. Apply and verify the fix without searching for another implementation
  (`CAP-DLV-adaptive-development#upstream-investigation`).
- The fastest batch size depends on the local workload. Measure the relevant alternatives on that workload
  (`CAP-DLV-adaptive-development#trial-selection`).
