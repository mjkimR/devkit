---
id: PLAN-intent-decision-source
spec: SPEC-intent-decision-source
---

# Technical plan for `SPEC-intent-decision-source`

## 1. Constitution & Invariant Review

- AC-01, AC-02. Read the user's decision in this task and `ADR-intent-records` §4 on sources and replacement.
  Preserve `ADR-human-decision-authority` §4 including discretionary means, and `ADR-decision-ledger` §4 for ADR changes.
- AC-03. Read `ADR-decision-context` §4 on one recorder and session limits and `INV-request-ownership#last-valid-owner`.
  A partial supersession removes required pairing. Keep the independent rejection and publication rules.
- AC-04. Read `CAP-DOCS-document-model#outcome-traces` and the task instruction about strength.
  Record the cross-package lifecycle and authoring change with reciprocal partial pointers before changing guidance.

## 2. Architecture Overview & Impact

Use plain Basis text in the existing template. Keep a cited clause where another record owns it.
The docs bundle owns authoring and the development bundle owns transfer, session and close instructions.
Use `target-docs.md` because handoff copies it even without a PADR. Wording stays open within the human decision.
Publish the project priority in one direct Intent with adoption by the documentation owner.
The decision and workflow contracts change, with corresponding delivery use cases and glossary.

The architecture inventory for Intent, decision records and traces leaves release-specific decisions and worker roles
intact. No change to the identity or storage in `DESIGN-choice-identity`, the states in `DOMAIN-delivery-relationships`
or operational signals and recovery commands. Reuse the existing tests' `test_intent_guidance.py#_choices`
and `devkit_docs/features/documents/models/traces.py#outcome_traces` to verify both forms. No dependency change.

## 6. Verification & Test Plan

- AC-01, AC-02. Run the Intent and settled decisions guidance and lookup tests and real choices in both modes.
  Compare the baseline template's one mandatory ADR per new answer with the filled direct template and project record.
- AC-03. Run settled decisions guidance tests and inspect Planning, handoff, close and Adaptive instructions.
- AC-04. Run writing guidance tests with the trace parser and check reciprocal supersessions and rule targets.
- Run sync and drift check, asset hygiene, CI rules, lint, types and `just test-affected -- -n 4`.
