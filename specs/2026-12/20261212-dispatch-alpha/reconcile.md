---
reconcile_id: REC-dispatch-alpha
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-agent-dispatch.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-dispatch-state/design.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/development/reference/dispatch.md
    resolution: modified
  - file: docs/decisions/2026-12/20261212-dispatch-acpx-runtime.md
    resolution: modified
  - file: extensions/devkit-dispatch/README.md
    resolution: modified
related_designs: [DESIGN-dispatch-state]
formal_docs:
  domain: "none: The local Job and Result objects introduce no shared identity or cross-feature lifecycle."
  operations: "none: Local status and stop introduce no shared incident routing or service ownership."
---

# Dispatch alpha reconciliation

The capability `CAP-DLV-agent-dispatch` owns the 22 rules of `PROP-dispatch-alpha-target`.
The CLI and Dispatch.execute in the independent dispatch feature implement selection, ordering,
attempt outcomes and local inspection. The public CLI tests exercise the seven cases in
`SPEC-dispatch-alpha`. The isolated wheel probe also exercised the installed acpx runtime
and Pi adapter with synthetic peers. No provider login or service behavior was tested.

## Structure and deployment

`ARCH-05-1-containers` and `ARCH-05-2-components` show the plugin and its independent feature.
`ARCH-07-deployment` describes both command registrations and the external runtime prerequisite.
The extension README gives setup steps. The dispatch reference owns launcher configuration, CLI
syntax and codes. Only the two planned rule traces in `ADR-dispatch-acpx-runtime` changed.
There are no delivered planned markers left in these targets.

## Responsibilities

- Design. `DESIGN-dispatch-state` records paths, schemas, ID derivation, ordering and lock
  ownership from `repositories/state.py` and `usecases.py`. Check interruption and continuation
  against `test_state.py` and `test_dispatch.py`.
- Domain. Job, Result and Session stay local to one extension feature. The capability explains
  the assignment and session distinction. The Codex feature and shared glossary are unchanged.
- Operations. The CLI advises on failure codes and the reference describes local recovery.
  Neither the supervisor nor the state repository creates a service or incident handoff.

CLI and use case entrypoints lead to the public contract. The state repository anchors the
datasheet. Tests, helpers, package initialization and unrelated launch code are omitted as
navigation anchors. Existing workflows, screens, skills and provider integrations remain outside scope.
