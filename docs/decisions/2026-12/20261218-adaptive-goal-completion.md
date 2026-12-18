---
id: ADR-adaptive-goal-completion
title: Define completion from the delegated outcome
summary: For open-ended requests, we let the existing adaptive Host judge progress against the delegated outcome, to pursue useful work without extra setup for small fixes, accepting judgment about provisional measures.
proposal: SPEC-adaptive-goal-pursuit
status: accepted
created_at: 2026-12-18
---

# [ADR-adaptive-goal-completion] Define completion from the delegated outcome

## 1. Context & Problem Statement

The adaptive entry tells the Host to continue useful work. `UC-advance-an-idea` describes one action.
When a user delegates a qualitative result, a working first version can still miss the intended use.
A misleading reduction in search results illustrates the risk in `MAT-adaptive-goal-pursuit-evidence`.

## 2. Decision Drivers

- Keep the original outcome and constraints observable after a failed attempt.
- Avoid routine setup and questions the project can answer.
- Keep one owner for the decision to continue.

## 3. Considered Options

- Keep the current wording. It costs nothing but leaves the stopping test implicit.
- Extend the existing entry (selected). It covers ordinary requests and requires judgment about provisional checks.
- Add an explicit shortcut. It signals effort but leaves ordinary requests needing the same decision and adds a second invocation to maintain.

## 4. Decision Outcome

- The existing Host continues useful authorized work toward the delegated result. → `CAP-DLV-adaptive-development` the **Goal pursuit** draft (MUST).
- Questions are limited to consequential decisions that only the user can settle after available facts are checked. → `CAP-DLV-adaptive-development` the **Goal clarification** draft (MUST).
- Representative usage tests the original request and makes inferred criteria visible. → `CAP-DLV-adaptive-development` the **Outcome evidence** draft (MUST).
- One entry lets a precise action finish with its familiar check and keeps clarification in one place.

## 5. Consequences

The Host can revise a technical choice without repeating discovery. A poor proxy can still lead to
misjudgment. Review evidence against required behavior whenever the measure changes.
Revisit a shortcut if users repeatedly need to override the inferred endpoint.

## 6. Confirmation

Review the bounded fix, misleading lookup, interruption, partial gain and incomparable baseline
scenarios in `SPEC-adaptive-goal-pursuit` against actual Host behavior. Bundle tests check the guidance.
