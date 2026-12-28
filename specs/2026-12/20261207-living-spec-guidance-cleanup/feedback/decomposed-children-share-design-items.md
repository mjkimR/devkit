---
id: FB-decomposed-children-share-design-items
title: Decomposed sibling proposals name the same design items, which concurrent Planning cannot reconcile
scope: repo
kind: suggestion
category: redundant-step
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/decomposer.md
origin: agent
severity: workaround
recurring: false
status: promoted
created_at: 2026-12-07
---

# [FB-decomposed-children-share-design-items] Decomposed sibling proposals name the same design items, which concurrent Planning cannot reconcile

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The decomposer returns per child a `scope` and `boundaries`, with `depends_on` edges, but
  nothing asks it to give each design item one owning child. Children of one draft can each describe the same change.
- **Proposed Procedure**: Ask the decomposer to assign each design item of the parent (a code change, a guidance
  change, an ADR revision) to exactly one child, and to name it in the Non-Goals of any other child whose scope
  mentions the same surface, citing the owning child's ID. Shared `boundaries.owns` paths can stay; shared design
  items cannot.
- **Expected Benefit**: Concurrent planning workers, who cannot see each other's branches, stop planning the same
  change twice, and the last proposal in a chain stops spending its spike on locating what siblings already own.
- **Cost & Risk**: One more output check in the decomposer; a coarse item list may still overlap at sentence level.
- **Attempted**: Hypothesis. In this Planning run the overlap was resolved by assumption (proposal Planning decisions
  A2) and a new Non-Goal.

## Diagnostic Details

- **Reproduction**: Compare the §3 designs of the six children of the Living Spec status simplification milestone on the
  base.
- **Expected / Actual**: Expected one child per design item; actual repeated items listed below.
- **Versions**: base `6862c59bb`.
- **Conditions**: Six children planned concurrently on separate `plan-*` branches.
- **Workarounds Attempted**: Stated the dependency's ownership as an assumption and excluded the item here.
- **Related Assets**: `SPEC-living-spec-guidance-cleanup`, `SPEC-decouple-planned-rule-markers`,
  `SPEC-opt-in-contract-evidence`, `SPEC-living-spec-status-unification`.

## Evidence

```text
- hygiene planned inventory: PROP-decouple-planned-rule-markers design item 3, and
  PROP-living-spec-guidance-cleanup Q3 "wire ... into devkit rules check -p hygiene".
- drift-reconciliation planned checks: PROP-decouple-planned-rule-markers item 4 and
  PROP-opt-in-contract-evidence "Drift-reconciliation fix", plus PROP-living-spec-guidance-cleanup Q3.
- docs/steering/glossary.md: owned and edited by three children; packages/devkit-docs/README.md by three.
- UC-keep-the-living-spec-consistent: edited by PROP-decouple-planned-rule-markers and PROP-living-spec-guidance-cleanup.
- ADR-planned-direction-placement: revised by three children (clause 7, the marker clauses, clause 9).
```

- **Disposition**: PROP-execution-size-xl-screening (Source feedback): the decomposer assigns each parent design item to exactly one child, and other children touching it name it as a Non-Goal citing the owner.
