---
id: PROP-context-refresh-reminder-target
title: Target Living Spec Structure for PROP-context-refresh-reminder
status: draft
proposal: PROP-context-refresh-reminder
created_at: 2026-12-31
targets:
  - file: docs/behavior/capabilities/host/CAP-HOST-lifecycle-observation.md
  - file: docs/behavior/capabilities/distribution/CAP-DIST-content-packages.md
  - file: docs/system/architecture/ARCH-05-1-containers.md
  - file: docs/system/architecture/ARCH-05-4-distribution-components.md
  - file: docs/reference/development/reference/distribution.md
  - file: docs/reference/development/reference/host.md
  - file: docs/reference/operations/OPS-host-hook-dispatch-routing.md
---

# [Blueprint] PROP-context-refresh-reminder

## 1. System capabilities

### `CAP-HOST-lifecycle-observation`

Add the installed handler under §4 and link the delivered service entry point.

1. **Compact cue**: WHEN the reminder handler receives Codex `SessionStart` with source
   `compact`, it MUST return fixed advisory context directing the recipient to try
   `uv run devkit context refresh` within its permissions and verify work independently.
2. **Other sources**: IF the event, host or source does not match, THEN the handler MUST
   return an empty response.
3. **Stateless reminder**: The handler MUST operate without reading assignments, persisting
   data, copying event fields into output or initiating recovery.

### `CAP-DIST-content-packages`

Add the `context-reminder` row to the built-in bundle inventory in §4. Identify its
single Codex hook, event and matcher. Keep selection and ownership semantics in
`CAP-HOST-lifecycle-observation` §§2–3.

1. **Optional reminder**: The `devkit-dist` wheel MUST ship `context-reminder` as a
   separately selected bundle with automatic selection disabled.

## 2. Use cases and guidance

`UC-route-development-intent` retains its existing continuation check. No screen or
new user journey. In the source development constitution and recovery guidance, make
the no-signal path explicit for native children and unsupported hosts. Keep the
invitation independent of remembering a task and the read conditional on access.

## 3. Structure and ownership

Add the bundle to the inventories in `ARCH-05-1-containers` and
`ARCH-05-4-distribution-components` against the distribution wheel entry points.
The existing host service boundary in `ARCH-05-2-components`, native response in
`ARCH-08-1-agent-output` §2 and hook taxonomy in `ARCH-08-2-resource-taxonomy` §2
already cover it. No new runtime, workflow dependency or revision to an accepted decision.

## 4. Maintenance and verification

- Distribution reference lists the bundle. Host reference owns project-wide selection, host review,
  PATH, removal and supported delivery limits. Verify both against a clean installation.
- Operations. Add the missing reminder case to `OPS-host-hook-dispatch-routing`.
  Check the receipt and registration first. A valid non-observer can have
  `last_received: null` even after delivery. Route unsupported recipients to manual
  guidance and check correct routing with a child and a disabled installation.
- Domain. `DOMAIN-bundle-selection-and-installation` already distinguishes selection
  and installation. The added bundle uses those states without new identities.
- Design. `DESIGN-working-context` owns note storage. The handler never opens it
  and adds no persistent format. Verify with unreadable storage and repeated events.
