---
title: "Weigh the benefit against the extent of the change"
summary: "Read when choosing between a small edit and a broader redesign, including a rewrite of devkit."
---

# Weigh the benefit against the extent of the change

Subject: change-value
Owning area: none
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner chose to weigh the benefit against the extent of the change and to consider even a rewrite for a substantial lasting gain.

## Situation

An agent compares ways to achieve an agreed outcome in devkit. Estimates based on
human implementation time can overstate the work an agent will need.

## Priority

Weigh concrete gains over time against how much must change and who will be affected.
Give those effects more weight than estimates of human implementation time.
Consider even a full rewrite for a substantial lasting benefit. No cost bound stated.

## Left open

The owner left the size and method open within the authorized scope.
Comparing a broader option grants no authority to implement it.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Making estimated human effort the deciding factor despite a clear advantage in
lasting benefit relative to the extent of the change would reverse this priority.

## Examples

- Ordinary case. Several fixes have had to update the same parsing logic in three places.
  Compare the recurring savings of one parser with the cost of migrating all callers
  (`CAP-DLV-proposal-planning#ranked-tradeoff-decision`).
- Boundary case. A small fix costs less now but leaves three parsers that already disagree.
  If the drivers and settled priorities leave that trade-off unresolved in SDD Planning,
  put it to the owner
  (`CAP-DLV-proposal-planning#direction-tradeoff-question`).
