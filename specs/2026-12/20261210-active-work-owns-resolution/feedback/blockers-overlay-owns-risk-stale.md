---
id: FB-blockers-overlay-owns-risk-stale
title: ADR-blockers-overlay still records the docs-root-relative owns limit as a risk
scope: repo
kind: change-request
category: docs-mismatch
target: ADR-blockers-overlay
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-blockers-overlay-owns-risk-stale] ADR-blockers-overlay still records the docs-root-relative owns limit as a risk

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `ADR-blockers-overlay` section 5 lists as a risk that blockers inherit the active-work path
  mapping, so a proposal whose `boundaries.owns` entries are docs-root-relative maps only through its `target-docs.md`
  targets.
- **Proposed Procedure**: once `SPEC-active-work-owns-resolution` lands, drop that risk line (a wording repair the
  constitution allows without a new ADR); `CAP-DLV-proposal-planning#active-proposals` now resolves owns entries in
  `RULE-proposal-boundaries` order. Acceptance check: `devkit rules check` on the ADR passes and the risk line is gone.
- **Expected Benefit**: the Living Spec no longer states a limit that does not hold.
- **Cost & Risk**: none; wording only. The ADR was outside the write scope of the fixing unit.
- **Attempted**: not edited; restart once the spec is integrated.

## Evidence

```text
docs/decisions/2026-12/20261209-blockers-overlay.md section 5 Risks: "a proposal whose boundaries.owns entries are
docs-root-relative maps only through its target-docs.md targets"
SPEC-active-work-owns-resolution test_owns_entries_resolve_like_proposal_boundaries: docs-root-relative owns files map via=owns
```

- **Disposition**: docs/decisions/2026-12/20261209-blockers-overlay.md: the docs-root-relative owns risk is dropped (wording repair) now that SPEC-active-work-owns-resolution resolves owns entries in RULE-proposal-boundaries order; verified by `devkit rules check`.
