---
id: PROP-adaptive-parallel-exploration-target
title: Target Living Spec Structure for PROP-adaptive-parallel-exploration
status: draft
proposal: PROP-adaptive-parallel-exploration
created_at: 2026-12-18
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] PROP-adaptive-parallel-exploration: Target Living Spec Structure for Compare competing approaches in adaptive development

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-DLV-adaptive-development`

1. **Competing trials**: WHEN distinct approaches could change the choice and comparison fits the
   available effort, the Host SHOULD start with the smallest trials that can distinguish them.
2. **Common comparison**: WHEN starting competing trials, the Host MUST set one source state,
   representative workload, environment, mandatory checks, selection and tie criteria, per-trial
   effort limits and a reserve for independent evaluation and integration.
3. **Trial redirection**: WHEN redirecting effort after a trial stops, the Host MUST confirm that its
   writers have stopped or returned and preserve their results before reassigning ownership.
4. **Overlapping trials**: WHEN competing writers need the same scope, the Host MUST defer the next
   writer until it has checked and preserved the earlier result, dropped that exploratory assignment
   and cleared its boundary under `CAP-DLV-adaptive-development#assignment-brief`.
5. **Independent comparison**: WHEN selecting among competing trials, the Host MUST require an evaluator
   independent of the authors to reproduce the baseline and each finalist on the common inputs for
   the exact versions considered, treating a combination as a distinct candidate.
6. **Selection fallback**: IF no candidate has comparable independent evidence meeting the criteria,
   THEN the Host MUST retain the last verified result and report the unresolved gap.

Apply `CAP-DLV-adaptive-development#assignment-brief` and
`CAP-DLV-adaptive-development#writer-isolation` to trial writers. Preserve
`CAP-DLV-adaptive-development#task-check-tier`, `CAP-DLV-adaptive-development#batch-check-tier`
and `CAP-DLV-adaptive-development#batch-recovery`. Existing role and command interfaces suffice.

## 2. Use Cases Plan (docs/usecases/)

Extend `UC-advance-an-idea` step 5 and its examples with the PE1–PE5 scenarios. Follow the comparison
through step 6. Show serial fallback, interruption with a dirty checkout and no qualifying candidate.
Show an earlier same-path winner reapplied in a fresh task after boundary clearance.
Keep ordinary tasks on their existing path.

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

Promote `PADR-adaptive-trial-selection` at handoff and replace its draft traces on delivery.
Keep `ADR-adaptive-kernel-recast` and `CAP-DLV-adaptive-development#hub-only-collaboration`.
An architecture search for adaptive, delegation, parallel writers, competing trials and leads found
the relevant isolation policy in `ARCH-04-2-delivery-policy` and package and deployment boundaries
in `ARCH-05-2-components`, `ARCH-05-1-containers` and `ARCH-07-deployment`. The same Host dispatches
existing roles under `ARCH-04-1-ecosystem-boundaries`. No new authority, dependency, service or asset
projection changes those documents.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

Extend the adaptive skill's delegation reference and kernel guidance tests in `packages/devkit-adaptive/`.
Keep the reviewer read-only with only the existing permitted probe outputs. No CLI or SDD dependency.

## 5. System Before & After Comparison (Before & After)

Direct assignments already return to the Host. Competing assignments would share comparison inputs
and require independent reproduction before selection, separate from combined batch review.

## 6. Formal Responsibility Impact and Maintenance

At `d5ab2e2b32fb1b3f83b084d2fc805a90e3f64515`, the following owners suffice.

| Responsibility | Scope and owner | Maintenance and verification |
| --- | --- | --- |
| Domain | `CAP-DLV-adaptive-development#bounded-evidence` already covers trial evidence. Candidates remain ordinary task results. | Keep identity and lifecycle unchanged. Check source references in PE2–PE3. |
| Design | `CAP-DLV-adaptive-development` owns selection behavior. Its delegation reference explains local choices. No new persistence or algorithm interface. | Align guidance and test PE1–PE5 against the drafts. |
| Operations | `CAP-DLV-adaptive-development#current-context-record` retains ownership, work and next action. No new incident route. | Check PE4 against actual snapshots and preserved work on resume. |
