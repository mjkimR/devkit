---
id: PLAN-list-minor-sweep-findings
spec: SPEC-list-minor-sweep-findings
---

# Technical Plan: `SPEC-list-minor-sweep-findings` List the minor findings of a code sweep in its report

## 1. Constitution & Invariant Review

None. `ADR-code-sweep-coverage` keeps the report as the only repository write and the counts stay.

## 2. Architecture Overview & Impact

Guidance only: the `code-sweep` skill and its run protocol in `devkit-essential`, with
`CAP-DLV-maintenance-sweep#priorities` and step 5 of `UC-run-a-maintenance-sweep`.

## 3. Component & Interface Design

The skill states the priority rule. The run protocol owns the format of the report line.

## 4. Storage & State Management

None.

## 5. Error Handling & Edge Cases

A report without P3 findings has no list. Dropped candidates stay a count.

## 6. Verification & Test Plan

`test_code_sweep.py` states both rules. Then lint, types, `uv run devkit rules check` and `just test-affected`. Effort `low`.
