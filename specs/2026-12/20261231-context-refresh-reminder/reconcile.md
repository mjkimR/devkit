---
reconcile_id: REC-context-refresh-reminder
status: resolved
targets:
  - file: docs/behavior/capabilities/host/CAP-HOST-lifecycle-observation.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-4-distribution-components.md
    resolution: modified
  - file: docs/reference/development/reference/distribution.md
    resolution: modified
  - file: docs/reference/development/reference/host.md
    resolution: modified
  - file: docs/reference/operations/OPS-host-hook-dispatch-routing.md
    resolution: modified
related_operations: [OPS-host-hook-dispatch-routing]
formal_docs:
  design: "none: The handler returns an existing HookResponse and never opens the note store or persists an observation."
  domain: "none: The manifest uses the existing bundle, selection, receipt and registration states without new identities."
---

# Compaction reminder reconciliation

Compared `PROP-context-refresh-reminder-target` with implementation
3d2b04560c5459014ca1a7e70b7f88f318f1526a. All seven targets are modified.
No planned rule, promoted decision, feedback item or screen requires a transition.

- AC-01. The two entry points in `packages/devkit-dist/pyproject.toml` and opt-in manifest
  match `CAP-DIST-content-packages`, the distribution reference and the inventories in
  `ARCH-05-1-containers` and `ARCH-05-4-distribution-components`. The distribution wheel
  alone provides both. The CLI and wheel checks exercise discovery, selection and removal.
- AC-02. `CAP-HOST-lifecycle-observation` owns all three service rules.
  The host reference describes configuration and actual delivery limits.
  `OPS-host-hook-dispatch-routing` routes missing reminders through the inspected receipt,
  the generated Codex registration and optional host delivery. The installed command test
  verifies an empty observation, and real root, child and disabled trials separate a fresh
  cue from retained history. No support artifact changes.
- AC-03. Development guidance and both delegation paths expose the manual check even
  without remembered identifiers. `CAP-HARN-agent-guidance` and `CAP-DIST-working-context`
  already require independent recovery. The input-free reader, `UC-route-development-intent`
  and original continuation and access checks are unchanged. See the task evidence for
  scripted and independent model checks.

`DESIGN-working-context` keeps its current storage contract. The stateless service
in `packages/devkit-dist/src/devkit_dist/features/host/services/reminder.py` examines
only host, event and source. The tests include inaccessible storage and actual retirement.
`DOMAIN-bundle-selection-and-installation` already separates distribution from selection.
The clean checkout test restores one owned group without copying local trust.

Entry point review kept the reminder handler for the host and the opt-in manifest
for distribution. The test files, developer guidance, README and unrelated module
candidates do not define these interfaces.
