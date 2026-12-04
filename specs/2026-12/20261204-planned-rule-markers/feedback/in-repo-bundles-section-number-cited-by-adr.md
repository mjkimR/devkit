---
id: FB-in-repo-bundles-section-number-cited-by-adr
title: Removing a capability section cannot renumber the next one while an ADR cites it by number
scope: repo
kind: suggestion
category: other
target: CAP-DIST-in-repo-bundles
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-04
---

# [FB-in-repo-bundles-section-number-cited-by-adr] Removing a capability section cannot renumber the next one while an ADR cites it by number

## 2. Suggestion / Change Request (suggestion, change-request)

Nature: a cosmetic numbering gap kept to avoid breaking a section-number citation.

- **Current Procedure**: `SPEC-planned-rule-markers` deleted §7 Open Items of `CAP-DIST-in-repo-bundles`. Its
  blueprint asked to renumber §8, but `ADR-adaptive-dev-distribution` cites "`CAP-DIST-in-repo-bundles` §8" and
  `docs/decisions/` was outside the write scope, so the heading stays "## 8. Bundle Source Snapshots" after §6.
- **Proposed Procedure**: In a later change that may edit the ADR (a reference repair), renumber the heading to §7
  and update the ADR citation in the same commit, or cite the section by a rule ID instead of a number.
- **Expected Benefit**: Contiguous section numbers without a stale citation.
- **Cost & Risk**: Two-file edit; none beyond keeping the citation in step.
- **Attempted**: Hypothesis; the gap was kept deliberately.

## Evidence

```text
docs/capabilities/distribution/CAP-DIST-in-repo-bundles.md: "## 6. Project-Specific Mechanisms" then "## 8. Bundle Source Snapshots"
docs/decisions/2026-11/20261110-adaptive-dev-distribution.md:22 cites `CAP-DIST-in-repo-bundles` §8
```

## Resolution

- **Disposition**: Session fix (7dcfd069e): CAP-DIST-in-repo-bundles §8 is renumbered §7 together with the citing ADR-adaptive-dev-distribution; rules check passes.
