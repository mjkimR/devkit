---
id: PLAN-product-review
spec: SPEC-product-review
---

# Technical Plan for `SPEC-product-review`

## 1. Constitution & Invariant Review

No conflict. `ADR-essential-delegation-package`, `ARCH-04-1-ecosystem-boundaries` and `ARCH-07-deployment`
allow optional user-invoked content in the existing wheel. Preserve all existing skill and subagent contracts.

## 2. Architecture Overview & Impact

- US-1, AC-01 and AC-02. Register one globally eligible skill under the manifest's skills preset. The router
  chooses the review depth and loads only relevant local resources so a standalone review needs no project files.
- US-2, AC-03. Keep dispatch with the active coordinator. A conditional reference separates parallel evidence
  gathering from a brief-only design pass. Disclose missing coverage and label any solo reasoning as such.
- US-1 and US-2, AC-04. Keep the option of doing nothing. Trace the same task, failure and recovery across
  designs to expose shifted costs. Use a decision report and examples to make the comparison reproducible.
- `CAP-DIST-essential-bundle` owns the selectable asset inventory and review behavior. Update the inventory in
  `ARCH-05-1-containers` and `ARCH-05-2-components`, the README and installation guidance to match the skill.
  Design remains unchanged because projection already copies
  skill resources. Review modes add no persisted domain identity. Operations retain the existing selection and
  recovery paths, with no new runtime dependency or migration.

## 6. Verification & Test Plan

Run `just test essential` for default exclusion, projection, eligibility and local references (AC-01, AC-02).
Check the skill and examples against a solo review, coordinated redesign and missing moonshot (AC-02 to AC-04).
Run `uv run devkit sync --check`, `just lint-check`, `just check` and `just test-affected` on the combined change.
