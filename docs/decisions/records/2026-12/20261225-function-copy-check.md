---
id: ADR-function-copy-check
title: Report equal copies of a function before commit
summary: For helpers that planning misses, we move a private helper to a shared owner before reuse and report equal Python functions as an opt-in warning, to stop copies before they land, accepting that code written differently stays undetected.
proposal: SPEC-shared-code-catalog
status: accepted
created_at: 2026-12-24
---

# [ADR-function-copy-check] Report equal copies of a function before commit

## 1. Context & Problem Statement

A feature may not import a private helper of a sibling feature. Agents therefore copied the helper `revision` in the original
commit and in six replays, also when a table advised to share it. An advisory step leaves the copy in place, and only the
next sweep removes it.

## 2. Decision Drivers

- A copy does not land unnoticed.
- A justified copy stays possible, and its reason moves with the code.
- Few false reports.
- No new findings for a project that did not ask for the check.

## 3. Considered Options

- **Advice in planning only**: the cheapest. The replays still copied the helper.
- **A binding move before the feature work, without a check**: removed the new copy of the commit lookup in nine replays. One run left the old copy of
  another helper, and a helper that the plan never lists is not covered.
- **A binding move and an opt-in check for equal functions** (selected): catches the remaining equal copies at the cost of one rule.
- **A clone detector for similar code**: finds more. It reports deliberate parallel structure and needs tuning per language.
- **Refusing the commit**: the strongest. A justified copy would need a bypass.

## 4. Decision Outcome

We decided to move a private helper to a shared owner before reuse and to report equal functions.

- `extend` finishes as its own task before the feature work and leaves no local copy. In Adaptive work this order is a recommendation
  (`ADR-adaptive-host-discretion`).
- An opt-in rule reports Python top-level functions with equal syntax trees apart from the function name, decorators, docstring, annotations and
  the names of parameters and locals.
- The finding is a warning. A project can raise it to an error.
- A comment above a deliberate copy names the other function and the reason. The rule reports a comment that no longer applies.
- The move serves the first driver, and the comment the second. Equality instead of similarity serves the third.

## 5. Consequences

- **Positive**: The check found all seven known copies of `revision`.
- **Negative**: A move changes existing callers. The replays changed 18 to 25 existing files.
- **Negative**: Code with the same behavior in different words stays undetected, and so do copies in other languages.
- **Follow-up**: If copies in frontend code recur, test a comparison for TypeScript.

## 6. Confirmation

`RULE-function-copy` reports copies. The order of the move and the feature work is review only.
