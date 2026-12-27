---
id: ADR-shared-code-discovery
title: "Find reusable code and identify function copies"
summary: "For code reuse, we expose source markers by topic and offer a syntax-based copy check to catch duplicate helpers, accepting marker upkeep and missed equivalents."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-function-copy-check
  - ADR-shared-code-map
---

# [ADR-shared-code-discovery] Find reusable code and identify function copies

## 1. Context & Problem Statement

A feature may not import a private helper of a sibling feature. Agents therefore copied the helper `revision` in
the original
commit and in six replays, also when a table advised to share it. An advisory step leaves the copy in place, and only the
next sweep removes it.

Agents write a second version of code that the repository already has, because they do not know it exists. A periodic
sweep finds the copies later. A planner needs to see the existing symbol before the work starts. It must also recognize when
nothing fits, because a similar symbol with another contract causes a defect.

## 2. Decision Drivers

- A copy does not land unnoticed.
- A justified copy stays possible, and its reason moves with the code.
- Few false reports.
- No new findings for a project that did not ask for the check.

- The planner finds the owner without guessing its name or wording a query.
- The planner can tell a misleading symbol from a fitting one.
- The knowledge moves and disappears with the code.
- The cost in context stays small.
- Parallel tasks do not collide on a shared file.

## 3. Considered Options

### Report equal copies of a function before commit (ADR-function-copy-check)

- **Advice in planning only**: the cheapest. The replays still copied the helper.
- **A binding move before the feature work, without a check**: removed the new copy of the commit lookup in nine
  replays. One run left the old copy of
  another helper, and a helper that the plan never lists is not covered.
- **A binding move and an opt-in check for equal functions** (selected): catches the remaining equal copies at
  the cost of one rule.
- **A clone detector for similar code**: finds more. It reports deliberate parallel structure and needs tuning
  per language.
- **Refusing the commit**: the strongest. A justified copy would need a bypass.

### Show shared code as a topic map from source markers (ADR-shared-code-map)

- **Keep the repository search by the agent**: no new parts. It finds code well in small tasks but gives no sign
  of what a symbol excludes.
- **Ranked search over markers or all functions**: small output. The result depends on the query, and no score
  shows that nothing fits.
- **A generated or maintained catalog file**: easy to read. It goes stale and collides between branches.
- **A map of all names without markers**: no authoring. It led to excluded functions, because a name does not
  show a contract.
- **Cards written by an agent for every symbol**: covers private helpers in full. It needs a model run per
  symbol and a cache.
- **A topic map from source markers that opens in steps** (selected): one more comment per shared symbol. The
  planner reads a small
  complete group.

## 4. Decision Outcome

### Reuse and copy checks

- We decided to move a private helper to a shared owner before reuse and to report equal functions.
  (ADR-function-copy-check)
- `extend` finishes as its own task before the feature work and leaves no local copy. In Adaptive work this
  order is a recommendation (`ADR-adaptive-host-discretion`). (ADR-function-copy-check)
- An opt-in rule reports Python top-level functions with equal syntax trees apart from the function name,
  decorators, docstring, annotations and the names of parameters and locals. (ADR-function-copy-check)
- The finding is a warning. A project can raise it to an error. (ADR-function-copy-check)
- A comment above a deliberate copy names the other function and the reason. The rule reports a comment that no
  longer applies. (ADR-function-copy-check)
- Moving a helper makes reuse possible before a copy lands. A comment preserves the reason for deliberate
  copies. Checking equality limits false positives. (ADR-function-copy-check)

### Finding a shared symbol

- We decided to show shared code as a topic map that is read from source markers. (ADR-shared-code-map)
- A marker above the definition is the only record of a shared symbol. (ADR-shared-code-map) →
  `CAP-HARN-shared-code#fresh-scan`
- Each marker names one topic from a configured list, the situation the symbol serves and the one it excludes.
  (ADR-shared-code-map)
- The map takes no query. It shows topics and names first and one topic's markers on request. (ADR-shared-code-map)
- The names of the unmarked functions of the target package are a step of their own, so that a private helper is
  visible when a plan adds one. (ADR-shared-code-map)
- Complete groups help a planner find and assess a match. Markers move with the code and avoid a shared file.
  Opening the groups in steps limits context cost. (ADR-shared-code-map)

## 5. Consequences

- **Positive**: The check found all seven known copies of `revision`.
- **Negative**: A move changes existing callers. The replays changed 18 to 25 existing files.
- **Negative**: Code with the same behavior in different words stays undetected, and so do copies in other languages.
- **Follow-up**: If copies in frontend code recur, test a comparison for TypeScript.

- **Positive**: In the trials agents chose the correct symbol for all 36 tasks with a match.
- **Negative**: The names of a large package take 3000 to 4400 tokens and led to 13 of 16 random helpers.
- **Negative**: Authors write three comment lines per shared symbol and keep the topic list.
- **Neutral**: `devkit shared` named the artifact store that `ADR-prune-dist-cli-surface` removed. The new
  command shares only the name, and
  `[tool.shared]` is not the deprecated top-level table `[shared]`.
- **Risk**: The trials had at most 45 symbols. Measure the first screen before a repository has several hundred.
- **Follow-up**: If private helpers of other packages are the main miss after two sweeps, reconsider cards.

## 6. Confirmation

`RULE-function-copy` reports copies. The order of the move and the feature work is review only.

`RULE-shared-marker` checks the markers. The use of the map in planning is review only.
