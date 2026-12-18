---
reconcile_id: REC-adaptive-parallel-exploration
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/decisions/2026-12/20261218-adaptive-trial-selection.md
    resolution: modified
formal_docs:
  design: "none: The comparison is an agent procedure in competing-trials.md with no new algorithm interface or persisted format."
  domain: "none: Each writer still returns an ordinary task result with its original source and ownership."
  operations: "none: Interruptions use the existing failure checkpoint and boundary list with no new incident route."
---

# Reconciliation for `SPEC-adaptive-parallel-exploration`

## Contract coverage

- `CAP-DLV-adaptive-development` rules 61–67 cover all six drafts in
  `PROP-adaptive-parallel-exploration-target` and the fresh application of an earlier winner.
  The existing candidate selection rule resolves ties. The task and batch tiers still apply.
- `UC-advance-an-idea` extensions 5f–5f2 and scenario 21 follow PE1–PE5 through step 6.
  The existing interruption and repair extensions still cover dirty work and combined failure.
- `ADR-adaptive-trial-selection` now cites the three corresponding rule IDs.
  The decision is unchanged. No target carries a planned rule or planned document delivered here.

## Scope and verification

At f99c89e2b, the skill, delegation, evidence and tier references route to the comparison procedure.
The existing skill and references entrypoints already include it. The mechanism stays in guidance.
The Host still controls boundaries, current context and landing. No role, command, dependency or
projection mechanism changes, so the architecture assessment in `PLAN-adaptive-parallel-exploration` holds.
The boundary replay used real checks on controlled inputs. Scheduling and cost assumptions establish
no live speedup. No work is deferred.
