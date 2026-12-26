---
reconcile_id: REC-sdd-delegation-depth
status: resolved
targets:
  - file: docs/system/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-sdd-delegation-depth.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261207-spec-worktree-orchestrator.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261208-orchestration-stance-as-docs-skill.md
    resolution: modified
  - file: docs/direction/intents/delivery/sdd-delegation-depth.md
    resolution: modified
formal_docs:
  design: "none: the four guidance assets change no executable algorithm, storage or message format."
  domain: "none: the worker and specialist example introduces no role or change of ownership."
  operations: "none: the wave fallback, failed-call handling and recovery commands are unchanged."
---

# Reconciliation of `SPEC-sdd-delegation-depth`

## Contract comparison

Against d02a5ea126a32adee3cd978faaa145d0ab8796fd, `spec-delegate` and both worker contracts direct
document discovery to the same authority check. `CAP-DLV-delivery-roles#delegation-authority` owns that
check. `CAP-HARN-agent-guidance#orchestration-stance-as-base` points to it while preserving the SDD
overrides. The wave example in `ARCH-04-delivery-strategy` §5 preserves the writing leaf's limits.
The lens example retains the sibling batch and one snapshot pair. The three integration modules in
`TASKS-sdd-delegation-depth` check these instructions.

`ADR-sdd-delegation-depth` partially supersedes the maximum chain in `ADR-spec-worktree-orchestrator`
and its retention in `ADR-orchestration-stance-as-docs-skill`. Both earlier records carry reciprocal
markers. The delivery roles capability adopts `global/intent/sdd-delegation-depth`. No planned rule
or planned document in these targets becomes current.

## Scope and evidence

The discovery arrangement stays internal to `UC-plan-and-hand-off-a-proposal` and
`UC-drive-development-to-integration`. Both retain their actors, checks, handoffs and postconditions.
The existing `spec-delegate` entrypoint and the harness bundle entrypoint cover the changed guidance.
The additional worker and wave files supply examples and need no separate document entrypoint.

Only the guidance, its tests and the sync receipt changed outside the documentation and Unit.
The bundle adds no design mechanism or persisted format, no domain identity or state transition,
and no operational failure or recovery action. The Essential and Adaptive sources are unchanged.
