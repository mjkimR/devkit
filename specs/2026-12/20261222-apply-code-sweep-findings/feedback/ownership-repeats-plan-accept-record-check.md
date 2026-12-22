---
id: FB-ownership-repeats-plan-accept-record-check
title: The ownership check repeats the plan-accept record check
scope: repo
kind: suggestion
category: duplication
target: packages/devkit-spec/src/devkit_spec/features/governance/services/ownership.py
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-22
---

# [FB-ownership-repeats-plan-accept-record-check] The ownership check repeats the plan-accept record check

## 1. Friction

- **Context**. The deferred part of finding 13 in `MAT-graph-cli-code-sweep`.
- **Expectation**. One reader decides whether a decision record is a valid plan acceptance.
- **Actual**. `_approval` checks the record fields again, because the parser in the workflow feature of `devkit-agt` is private
  and reads the live checkout. A change to the record schema has to be made twice.
- **Workaround**. None needed today. Both checks agree.
- **Suggestion**. When the decision record schema next changes, export a parser for record content from `devkit-agt`, decide
  whether the stricter checks of `_approval` stay and declare the feature edge.

## Evidence

`_approval` in `ownership.py` and `packages/devkit-agt/src/devkit_agt/features/workflow/repositories/unit/decisions.py`.

## Disposition

Resolved by `SPEC-close-sweep-follow-ups`. `_approval` reads the record fields with `parse_record` of `devkit-agt` and keeps only
its stricter author and note checks. Tests refuse eight malformed records on both sides of the transfer.
