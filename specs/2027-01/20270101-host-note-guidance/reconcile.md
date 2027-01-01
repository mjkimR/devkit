---
reconcile_id: REC-host-note-guidance
status: resolved
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-working-context.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/system/designs/distribution/DESIGN-working-context/design.md
    resolution: modified
  - file: docs/reference/development/reference/working-context.md
    resolution: modified
  - file: docs/reference/development/reference/distribution.md
    resolution: modified
  - file: docs/reference/development/reference/host.md
    resolution: modified
  - file: guides/MIGRATION.md
    resolution: modified
related_designs: [DESIGN-working-context]
formal_docs:
  domain: "none: WorkingContext still binds one assignment per key and advances only that note's revision."
  operations: "none: DispatchHostHook and InspectHost still use the receipt and route missing cues to the host reference."
---

# Reconciliation of `SPEC-host-note-guidance`

- AC-01 and AC-02. `CAP-DIST-working-context` owns private refusals. Compared the project CLI,
  use case and unverified advisory with the distribution error table and working context payloads.
  Invalid changes identify a known field without exposing input. A filtered name with no match or multiple matches uses
  the same conditional advice. The CLI integration cases verify both formats.
- AC-03 and AC-04. `CAP-HARN-agent-guidance` owns the recovery and correction instructions.
  `UC-route-development-intent` steps 2s and 2r cover separate saves and the independent handoff.
  Checked deployed guidance, both approach routes and the two-note exercise. The common pointer
  changes no modeled action. Existing CLI and bundle entrypoints already reach these operations.
  Rejected test, inventory, migration and model candidates as secondary references.
- AC-04. Compared `DESIGN-working-context` to the project repository's ContextStore.read,
  records and locked paths and the CLI partial-restore fixture. A missing per-note lock differs
  from an unsafe existing one. `DOMAIN-delivery-relationships` still describes the same binding
  and version, with no new storage or ownership.
- AC-05. Compared the host reference and migration link with the two-checkout fixture and
  `CAP-HOST-lifecycle-observation` on exact receipt ownership.
  Rechecked the local-file case separately from Git-tracked hooks under `CAP-DIST-workspace-ownership` §2. `OPS-host-hook-dispatch-routing`
  points to the same host reference. No dispatch, sync, trust or hook change.
- No planned rule delivered, glossary addition, new architecture edge, decision change or deferred work.
  Both requested historical edits remove only the last blank line.
