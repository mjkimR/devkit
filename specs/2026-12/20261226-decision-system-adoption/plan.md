---
id: PLAN-decision-system-adoption
spec: SPEC-decision-system-adoption
---

# Technical Plan: `SPEC-decision-system-adoption` Apply the decision system to devkit's own documents

## 1. Architecture Overview & Impact
- Target Area: living documents, bundle guidance and two comments. No command, interface or stored format changes.
- `CAP-HARN-shared-code#move-escalation` keeps the question and gains the exception that `CAP-DOCS-documentation-ownership#protected-changes`
  already gives in general. The paragraph on ordering claims in `CAP-DLV-backlog-and-milestones` gains the same order of steps.
- Settled from: `CAP-DOCS-documentation-ownership`, `ADR-decision-context`, `ADR-invariant-documents` and the user's instruction in
  the human decisions milestone that agents choose the extent.
- Design, domain and operations: `DOMAIN-feedback-lifecycle` keeps meanings only; no design or operations document is affected.

## 2. Component Breakdown & Interface Contracts
- `DOMAIN-feedback-lifecycle`: the status table becomes the meaning of a match and a citation. `CAP-DLV-delivery-workflows`: a citation.
- `code-sweep` `docs-drift.md`, and the marker help texts in `devkit-agt` and `devkit-dist`: name both rule kinds.
- `shared-code.md`, `backlog.md`, `planning.md`: the lookup before the question. `proposal-rejection.md` takes the steps for a claimed draft
  from `backlog.md`, because both discard the plan branch.

## 3. Verification & Test Plan
- AC-01: `uv run devkit rules check`, and review of the text.
- AC-02: `test_code_sweep.py`. AC-03: `test_shared_code_guidance.py` and `test_ordering_claim_guidance.py`. AC-04: `test_backlog_roles_guidance.py`, `test_bundle_budgets.py`.
- `just lint-check`, `just check`, `just test-affected`.
