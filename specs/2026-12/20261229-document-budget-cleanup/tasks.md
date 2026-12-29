---
id: TASKS-document-budget-cleanup
spec: SPEC-document-budget-cleanup
plan: PLAN-document-budget-cleanup
---

# Tasks for `SPEC-document-budget-cleanup`

## Wave 1

- [x] [T-01] Tighten `CAP-DLV-delivery-workflows` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md_
- [x] [T-02] Tighten `CAP-DOCS-document-lookup` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md_
- [x] [T-03] Tighten `CAP-DOCS-document-model` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/documents/CAP-DOCS-document-model.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/behavior/capabilities/documents/CAP-DOCS-document-model.md_
- [x] [T-04] Tighten `CAP-GOV-spec-rules` without changing its contracts.
  - **_Boundary**: `docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run devkit rules check docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md_
  - _Exit-Check: uv run devkit rules check -p hygiene_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main --tier all_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD 7e21ddf72e2a9dba8f2d47b1e09ea8c75d23712c, observed merge base
4c8557feabf7cac0da87f5caa5de14732621aae9. Tasks T-01, T-02, T-03 and T-04.

1. T-01 through T-04 changed only their declared guides. The orchestrator registered the three
   exact history ceilings in `.devkit/config.toml` after writers stopped. No sync outputs.
2. No deviations. Restricted editors and per-operation approval supported parallel writes.
   HEAD and index stayed fixed. The file union alone cannot attribute a sibling edit.
3. Document checks, hygiene (zero warnings), lint, types and all-tier selection passed (68 tests).
   In task order, 73,441 / 65,320 / 64,925 / 65,009 bytes. All 338 lookups retained their metadata,
   including 50 decision and 979 test links. All three historical files matched their original bytes.
4. No unmet purpose or expected failure. The two-dot comparison with moving main shows the inverse of
   its unrelated blank-line cleanup in the context routing spec. The branch diff is clean.
5. Ready for independent review. No dependent wave or question.
