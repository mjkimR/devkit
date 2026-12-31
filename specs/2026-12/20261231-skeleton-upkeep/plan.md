---
id: PLAN-skeleton-upkeep
spec: SPEC-skeleton-upkeep
---

# Technical Plan: `SPEC-skeleton-upkeep` Restore missing documentation and compare installed seeds safely

## 1. Constitution & Invariant Review

Preserve the presence-only sync contract in `CAP-DIST-workspace-ownership` and `CAP-DIST-sync-and-transactions`. The seed digest describes the installed input only. Explicit comparison belongs to documents. No approval or governance change. `CAP-DOCS-docs-bundle` owns offline guidance.

## 2. Architecture Overview & Impact

Reuse the distribution journal and receipt codec. The documents feature owns installed seed discovery and comparison. Governance reuses that inventory via the existing documents dependency. Add no feature edges.

## 3. Component & Interface Design

```text
installed seed -> sync -> optional baseline_sha256 in seeded[]
installed seed + receipt + project -> docs skeleton [--diff]
seed inventory + snapshot -> RULE-docs-entrypoint -> explicit missing-only repair
```

## 4. Storage & State Management

Preserve known origin across syncs by bundle, asset and path. Leave unknown origins absent. Keep content out of the receipt. Use the installed docs bundle without a network dependency.

## 5. Error Handling & Edge Cases

Treat a symlink or directory as occupied. Skip unsafe ancestors. Warn without overwriting. Existing installations stay usable without digest fields. Offer only local manual merging.

## 6. Verification & Test Plan

Exercise receipt round trips and locked sync for AC-03, the source rule and installed consumer for AC-01 and AC-02, and CLI text, JSON and opt-in differences for AC-04. Run lint, type checks, affected tests, rules and sync checks.
