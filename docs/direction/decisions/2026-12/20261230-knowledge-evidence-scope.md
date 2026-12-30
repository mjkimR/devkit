---
id: ADR-knowledge-evidence-scope
title: "Use one evidence standard for internal and external findings"
summary: "For reusable findings, we use one Knowledge format across sources so readers can compare evidence, accepting that authors must check applicability even for familiar local results."
proposal: SPEC-docs-layer-intents
status: accepted
created_at: 2026-12-30
---

# [ADR-knowledge-evidence-scope] Use one evidence standard for internal and external findings

## 1. Context & Problem Statement

A team can reproduce an effect locally that a published report describes under other conditions.
Treating only the report as Knowledge leaves the local result buried in raw material.
The owner chose trust and reuse across origins in global/intent/docs-knowledge.

## 2. Decision Drivers

- Let readers compare verified observations under their actual conditions.
- Keep collection inexpensive and project decisions traceable.

## 3. Considered Options

- **Keep external findings alone.** Readers must reconstruct lessons from local trials.
- **Split Knowledge by origin.** A single explanation drawing on both sources would have two homes.
- **Share one evidence standard (selected).** Each source needs verification, and a reader can compare both in one explanation.

## 4. Decision Outcome

- Internal and external findings share one home per sense. → `CAP-DOCS-documentation-ownership#knowledge-senses`
- Both use the same supporting passages and limits. → `CAP-DOCS-document-model#evidence-coverage`
- Readers check project adoption separately. → `CAP-DOCS-documentation-ownership#adoption-boundary`

## 5. Consequences

An author can cite a retained local material and a published passage together. A private source can
limit who can verify a claim. Keeping the passage local preserves existing disclosure limits.

## 6. Confirmation

Review the installed Knowledge guidance and compare the two sources in the reference example.
The integration tests in `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`
check the evidence and adoption instructions.
