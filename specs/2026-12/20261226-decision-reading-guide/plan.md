---
id: PLAN-decision-reading-guide
spec: SPEC-decision-reading-guide
---

# Technical Plan for `SPEC-decision-reading-guide`

## 1. Constitution & Invariant Review

- AC-01. `ADR-purpose-grouped-docs` §4 preserves roots and suffixes.
- AC-02. `ADR-project-steering-reading` §4 and `CAP-DOCS-document-model#steering-documents` separate full reads and summaries.
- AC-03. `ADR-human-decision-authority` §4 and `CAP-DOCS-document-lookup` §3.11 require scoped evidence.
  Keep previous output per `PLAN-intent-applicability-and-purpose` §5.
- AC-04. `ADR-adaptive-host-discretion` §4 as limited by the Steering decision and
  `ADR-active-orchestrate-delegation` §4 preserve different methods and costs.
- AC-05. `INV-request-ownership#origin-is-history`, `INV-request-ownership#completion-proof` and
  the Host's companion scan wording govern evidence. No decision changes.

## 2. Architecture Overview & Impact

US-1 follows the prefix map in `devkit_dist.base.docs_layout` and the existing background validator.
Change messages and guides together to avoid treating a glossary as direction. US-2 uses two working
feature queries and a planned-route test with the existing selection fixtures. No helper or dependency.
Keep the companion scan diagnostic in the document model table. The Host integrates it after the scan
repair and verifies both together. No scan implementation here.

`ARCH-04-delivery-strategy` keeps its design trigger and `ARCH-05-2-components` its existing reader and rules.
The choice reader and pickup records retain their algorithms and formats, so design and domain identity
stay unchanged. The upgrade guide applies existing manual recovery without changing an operations procedure.

## 6. Verification & Test Plan

- AC-01. Compare guide pairs with GROUPED and both nested archive forms with grouped_path.
- AC-02. Run the steering rule tests and docs bundle tests. Inspect the seed and rule guide.
- AC-03. Exercise owner-only selection and development guidance in integration tests.
- AC-04. At intake the package example returned zero rows. Run both replacement commands and compare
  the inventory with spec-specify, spec-plan and spec-sync.
- AC-05. Compare roadmap text to the invariant and the warning to the Host's companion wording.
  The Host checks scan behavior on the combined revision.

Run sync, targeted pytest and choice E2E, `just lint-check`, `just check`, `just test-affected` and CI rules.
