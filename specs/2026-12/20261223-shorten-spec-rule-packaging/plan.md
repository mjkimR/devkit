---
id: PLAN-shorten-spec-rule-packaging
spec: SPEC-shorten-spec-rule-packaging
---

# Technical Plan: `SPEC-shorten-spec-rule-packaging` Shorten the governance rule packaging reference

## 1. Architecture Overview & Impact

For US-1 and AC-01, condense section 4.3 of `CAP-GOV-spec-rules` in place to preserve inbound
references. Package ownership, runtime behavior, domain terms and operating procedures stay
unchanged. No architecture, design, domain, operations or decision updates are needed.

## 2. Component Breakdown & Interface Contracts

Keep the rule lists and remove repeated explanations of how deployed tests load a subclass.

## 3. Verification & Test Plan

Compare inline identifiers and surrounding sections to the original. Measure UTF-8 bytes
and run `uv run devkit rules check -p hygiene`.
