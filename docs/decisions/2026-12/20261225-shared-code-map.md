---
id: ADR-shared-code-map
title: Show shared code as a topic map from source markers
summary: For code that agents write again because they do not know it exists, we show marked shared symbols as a topic map that opens in steps, to find the owner without a query, accepting markers that authors must write.
proposal: SPEC-shared-code-catalog
status: accepted
created_at: 2026-12-24
---

# [ADR-shared-code-map] Show shared code as a topic map from source markers

## 1. Context & Problem Statement

Agents write a second version of code that the repository already has, because they do not know it exists. A periodic
sweep finds the copies later. A planner needs to see the existing symbol before the work starts. It must also recognize when
nothing fits, because a similar symbol with another contract causes a defect.

## 2. Decision Drivers

- The planner finds the owner without guessing its name or wording a query.
- The planner can tell a misleading symbol from a fitting one.
- The knowledge moves and disappears with the code.
- The cost in context stays small.
- Parallel tasks do not collide on a shared file.

## 3. Considered Options

- **Keep the repository search by the agent**: no new parts. It finds code well in small tasks but gives no sign of what a symbol excludes.
- **Ranked search over markers or all functions**: small output. The result depends on the query, and no score shows that nothing fits.
- **A generated or maintained catalog file**: easy to read. It goes stale and collides between branches.
- **A map of all names without markers**: no authoring. It led to excluded functions, because a name does not show a contract.
- **Cards written by an agent for every symbol**: covers private helpers in full. It needs a model run per symbol and a cache.
- **A topic map from source markers that opens in steps** (selected): one more comment per shared symbol. The planner reads a small
  complete group.

## 4. Decision Outcome

We decided to show shared code as a topic map that is read from source markers.

- A marker above the definition is the only record of a shared symbol. → `CAP-HARN-shared-code#fresh-scan`
- Each marker names one topic from a configured list, the situation the symbol serves and the one it excludes.
- The map takes no query. It shows topics and names first and one topic's markers on request.
- The names of the unmarked functions of the target package are a step of their own, so that a private helper is visible when a plan adds one.
- Reading a complete group serves the first two drivers. Source markers serve the third and fifth. Opening in steps serves the fourth.

## 5. Consequences

- **Positive**: In the trials agents chose the correct symbol for all 36 tasks with a match.
- **Negative**: The names of a large package take 3000 to 4400 tokens and led to 13 of 16 random helpers.
- **Negative**: Authors write three comment lines per shared symbol and keep the topic list.
- **Neutral**: `devkit shared` named the artifact store that `ADR-prune-dist-cli-surface` removed. The new command shares only the name, and
  `[tool.shared]` is not the deprecated top-level table `[shared]`.
- **Risk**: The trials had at most 45 symbols. Measure the first screen before a repository has several hundred.
- **Follow-up**: If private helpers of other packages are the main miss after two sweeps, reconsider cards.

## 6. Confirmation

`RULE-shared-marker` checks the markers. The use of the map in planning is review only.
