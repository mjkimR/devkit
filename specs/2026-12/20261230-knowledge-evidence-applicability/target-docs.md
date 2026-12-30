---
id: PROP-knowledge-evidence-applicability-target
title: Target Living Spec Structure for PROP-knowledge-evidence-applicability
status: draft
proposal: SPEC-knowledge-evidence-applicability
created_at: 2026-12-30
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
---

# [Blueprint] PROP-knowledge-evidence-applicability

## 1. System Capabilities Plan

Append the following rules under `CAP-DOCS-docs-bundle` §3.2. The existing source and eligibility
checks still apply to every claim. These drafts cover the additional questions an effect raises.

1. **Effectiveness claims**: WHEN an authorized writer describes a benefit, harm or comparative advantage,
   `knowledge.md` and `knowledge-writing` MUST prompt the writer to explain beside the claim how strongly
   the evidence supports it under the tested conditions.
   The instruction covers the actual comparison or its absence, observed outcomes, known costs, contrary
   results and unmeasured effects. Claims can share an explanation where support and limits coincide.
   Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.
2. **Transfer to the task**: WHEN a reader considers a finding as grounds for recommending a method,
   `knowledge-usage` MUST direct the reader to explain how far the evidence supports the intended outcome
   given the available alternative and fixed constraints.
   Separate the observation from the local prediction. Identify unchecked assumptions and the smallest
   comparison that could settle a gap affecting the recommendation. Adoption stays with the project owner
   under `CAP-DOCS-documentation-ownership#adoption-boundary`.
   Test: `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`.

## 2. Use Cases Plan

The docs bundle's linked `UC-adopt-in-an-existing-repository` retains the same installation path.
The guidance affects agents reading installed text. No setup interaction or screen changes.

## 3. Architecture & Decision Impact

A check of architecture passages on Knowledge, curation, effectiveness and applicability found
skill placement in `ARCH-05-1-containers` and `ARCH-05-2-components` and SDD rule applicability
in the latter. No skill placement, runtime dependency or SDD responsibility changes.
Keep `ADR-knowledge-evidence-scope` §4. Conditional prose is locally reversible.

## 4. Development Conventions & Governance

Change the three source assets and distribution checks named by the proposal. Keep the template
cue brief. The writing instruction owns evidence strength and the usage instruction owns the
reader's comparison with the task. Check the installed copies in the docs-only fixture.
The scenario review in the proposal checks meaning separately. Leave schema and CLI behavior intact.

## 5. Before and After

A procedure check and a compatible version can still leave the benefit and the actual choice unclear.
The writer identifies what was compared. The reader can see when a different outcome matters locally.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Existing owner and reason for no separate change | Verification |
| --- | --- | --- |
| Domain | `CAP-DOCS-documentation-ownership#knowledge-senses` still identifies one home per sense. Claims and limits stay prose. | Check the same passage with two different conclusions in AC-01. |
| Design | `CAP-DOCS-document-model#evidence-coverage` and the five-cell row in the Knowledge template retain the same representation. There is no new reader or stored field. | Check existing rows and the installed template in AC-04. |
| Operations | `CAP-DOCS-docs-bundle#evidence-gaps` and `CAP-DOCS-docs-bundle#incomplete-curation` retain the same routes for missing support. No diagnostic or recovery action changes. | Check the conflict and missing evidence in AC-02 and ordinary reuse in AC-04. |
