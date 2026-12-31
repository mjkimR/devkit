---
reconcile_id: REC-working-context-hardening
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
  - file: docs/reference/development/reference/distribution.md
    resolution: modified
  - file: docs/reference/development/reference/host.md
    resolution: modified
  - file: docs/reference/development/reference/working-context.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
related_designs: [DESIGN-working-context]
formal_docs:
  domain: "none: DOMAIN-delivery-relationships still identifies the same task, assignment keys, binding generation and note revision."
  operations: "none: OPS-host-hook-dispatch-routing handles hook receipt and delivery. Neither that route nor its normal observations changed."
---

# Reconciliation for `SPEC-working-context-hardening`

## Behavior and source agreement

- AC-01–04. `CAP-DIST-working-context` owns effective direction, resolve and refusal rules.
  In the project feature the use case verifies the active continuation, caller, assignment and exact
  version before the bound role controls a save. The repository refuses unlocked first discovery and
  provides a private diagnostic for malformed records. The distribution command reference covers
  payloads, shared callers and offline recovery. Replacement also tests the effective instruction, and a fresh writer inherits no local action. Older saved questions still need independent review.
- AC-05. The CLI and project presentation service expose clipped summaries and full inspection.
  `DESIGN-working-context` owns projection order, diagnostic derivation, lock ordering and field transitions.
  The migration guide covers callers upgrading from automatic detail. No stored format change.
- AC-06–07. `UC-route-development-intent` covers recovery and `CAP-HARN-agent-guidance` owns
  instructions before removal in `UC-plan-and-hand-off-a-proposal` and `UC-drive-development-to-integration`.
  Compare the installed guide and SDD paths, including policy-driven integration, with the E2E
  recovery, handoff and path-reuse scenarios. No new hook, deletion operation or change to authority.

## Boundaries and checks

The implementation at 268404248b1cd3c5962504e0814b49b01a719285 keeps `ARCH-05-2-components` project ownership and
`ARCH-05-1-containers` distribution. `DOMAIN-delivery-relationships` still distinguishes versions
from ownership. `OPS-host-hook-dispatch-routing` still directs a missed cue to manual recovery.
Existing CLI and use case entrypoints remain the first read. Select only the new projection service
as a design mechanism. The reviewed guidance inventory changes for the added retirement rule only.
The modeled context loads and task evidence checks do not change. Recheck source and installed guidance.
No delivered planned markers, source feedback, deferred work or support artifacts.
