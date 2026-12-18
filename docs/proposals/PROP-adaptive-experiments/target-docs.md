---
id: PROP-adaptive-experiments-target
title: Target Living Spec Structure for PROP-adaptive-experiments
status: draft
proposal: PROP-adaptive-experiments
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] PROP-adaptive-experiments: Target Living Spec Structure for Use experiments to redirect adaptive development

## 1. System Capabilities Plan (docs/capabilities/)

Add rules alongside `CAP-DLV-adaptive-development#bounded-evidence` and
`CAP-DLV-adaptive-development#useful-alternatives`
(`docs/capabilities/delivery/CAP-DLV-adaptive-development.md:91-94,137-139`).

1. **Experiment selection**: WHEN a material implementation choice remains uncertain, the Host SHOULD
   investigate relevant open-source designs and choose the least costly observation or trial likely to
   distinguish the options. Before reusing upstream code or adopting a dependency, the Host MUST check
   provenance, licence compatibility and maintenance costs. An unresolved permission blocks that reuse.
2. **Experiment decisions**: WHEN trial results challenge an implementation assumption, the Host MUST
   preserve a recoverable working result, compare candidates under equivalent conditions and revise the
   next action within the agreed goal. The Host MAY return to investigation at any point. It SHOULD carry
   forward a failed assumption and its reopening condition only while relevant to subsequent choices.
3. **Experiment stopping**: WHEN a trial reaches its stop condition, the Host MUST end that trial.
   If no affordable test could reasonably change the choice, the Host MUST exercise the best retained
   implementation in representative use or report what prevented verification and identify the remaining gap.

## 2. Use Cases Plan (docs/usecases/)

Extend step 4 of `UC-advance-an-idea` (`docs/usecases/delivery/UC-advance-an-idea.md:36`). A search
optimization moves from matching to traversal after profiling. A candidate that loses matches fails.
On resume the Host can reproduce the failure, choose another method and verify the retained command.
Also cover unavailable upstream evidence, diminishing returns and a direct fix with no research detour.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

Keep the approach and current-context ownership of `ADR-adaptive-development-and-research`. No new service or store.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Update the adaptive-dev evidence and iteration guidance and exercise the scenarios in bundle checks.
Keep the work inside the active task without invoking another research entry or creating a trial ledger.

## 5. System Before & After Comparison (Before & After)

The bounded trial at `docs/capabilities/delivery/CAP-DLV-adaptive-development.md:91-92` gains explicit
choices after a result arrives. The Host can retain, discard or investigate again before final verification.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | Goal and constraints retain their meaning. | `CAP-DLV-adaptive-development#iteration-scope` | Preserve the same search workload and match criteria. |
| Design | Experiment selection stays in coordinator guidance. | `CAP-DLV-adaptive-development#bounded-evidence` | Check the traversal pivot and rejected candidate. |
| Operations | Trial outcomes need no new runtime recovery procedure. | `CAP-DLV-adaptive-development#truthful-verification` | Exercise blocked verification and report the gap. |
