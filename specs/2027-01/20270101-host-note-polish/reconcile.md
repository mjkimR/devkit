---
reconcile_id: REC-host-note-polish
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
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
    resolution: modified
  - file: docs/reference/development/reference/working-context.md
    resolution: modified
  - file: docs/reference/development/reference/distribution.md
    resolution: modified
  - file: docs/reference/development/reference/host.md
    resolution: modified
related_designs: [DESIGN-working-context]
related_domains: [DOMAIN-delivery-relationships]
formal_docs:
  operations: "none: OPS-host-hook-dispatch-routing still directs missing cues to manual recovery. Hook events, diagnostics and registration are unchanged."
---

# Reconciliation of `SPEC-host-note-polish`

Compared with the source through d63afd50a, including the verified fix for review-01.

- `CAP-DIST-working-context` owns optional initial changes, default naming and exact-version
  retirement. The project use case validates a fresh binding before its sole write. Its checkpoint
  rules replace direction, clear omitted pending questions and require review of outstanding work.
  The CLI integration suite checks compact text, JSON and pagination against the projection.
- `CAP-HARN-agent-guidance` and `UC-route-development-intent` cover the Host's retained checkout,
  correction procedure and independent evidence. The deployed guide tests exercise the minimal bind
  and recovery. `context_spans.tsv` tracks the reviewed guide, constitution and guidance contract.
  No new routing transition or model input. No delivered planned rule remains.
- `DESIGN-working-context` explains the initial fields, projection and path sensitivity against
  the project use case, service and store. `DOMAIN-delivery-relationships` distinguishes the
  performing checkout and the preserved assignment version in the delayed-update example.
  The existing glossary entries for assignment note and binding still apply.
- The command and host references, migration guide and package READMEs reflect the CLI and
  devkit-dist registration keys. The stale advice follows the model error and sharing test.
  Earlier evidence and independent verification still govern both approaches.
- `ARCH-05-2-components` retains the project boundary and `ADR-host-working-notes` §4 remains in force.
  The host reminder service and dispatch routing are unchanged. `OPS-host-hook-dispatch-routing`
  still directs a missing cue to the Host's manual recovery, with no new event or diagnostic.
  No new ADR, source feedback or deferred scope.
- Entrypoint derivation found no missing declared files. Retain the CLI and use case for behavior,
  the development bundle for guidance and the service, use case and store for the design. The
  generated test, migration, error model and cross-package candidates add no better starting point.
