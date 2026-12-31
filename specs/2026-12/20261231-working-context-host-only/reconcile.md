---
reconcile_id: REC-working-context-host-only
status: resolved
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-working-context.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/host/CAP-HOST-lifecycle-observation.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/direction/decisions/2026-12/20261231-host-working-notes.md
    resolution: modified
  - file: docs/reference/background/glossary.md
    resolution: modified
  - file: docs/reference/development/reference/distribution.md
    resolution: modified
  - file: docs/reference/development/reference/host.md
    resolution: modified
  - file: docs/reference/development/reference/working-context.md
    resolution: modified
  - file: docs/reference/operations/OPS-host-hook-dispatch-routing.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/system/designs/distribution/DESIGN-working-context/design.md
    resolution: modified
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
    resolution: modified
  - file: docs/work/proposals/PROP-context-checkpoint-automation/proposal.md
    resolution: modified
  - file: docs/work/roadmap/MS-agent-working-context.md
    resolution: modified
  - file: guides/MIGRATION.md
    resolution: modified
  - file: packages/devkit-development/README.md
    resolution: modified
  - file: packages/devkit-dist/README.md
    resolution: modified
related_designs: [DESIGN-working-context]
related_domains: [DOMAIN-delivery-relationships]
related_operations: [OPS-host-hook-dispatch-routing]
---

# Host note ownership

- `ADR-host-working-notes` and `CAP-DIST-working-context` govern the narrower operations.
  `DESIGN-working-context` follows WorkingContext and ContextStore through the unchanged file keys,
  current thread, private fields, held identities and retirement. Old delegate files are inert.
  `DOMAIN-delivery-relationships` shows two Host investigations with independent revisions.
- `CAP-HARN-agent-guidance`, `UC-route-development-intent`, `UC-plan-and-hand-off-a-proposal`
  and `UC-drive-development-to-integration` now use ordinary briefs and handoffs for delegates.
  Recovery and retirement stay with the Host. Reviewed the installed guidance and refreshed its text inventory.
- `CAP-HOST-lifecycle-observation` and `OPS-host-hook-dispatch-routing` match the stateless compact cue.
  The text addresses the Host. Transport does not authenticate the recipient.
- `ARCH-05-1-containers` and `ARCH-05-2-components` keep ownership in the project feature.
  Command help, migration steps, references, glossary and both package guides match the Host inputs.
- The long-task milestone still needs comparative rollout evidence. `PROP-context-checkpoint-automation`
  remains an independent draft. No automation, durable note copies or new delegate protocol shipped.
