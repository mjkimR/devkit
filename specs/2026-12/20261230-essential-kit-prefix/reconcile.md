---
reconcile_id: REC-essential-kit-prefix
status: resolved
targets:
  - file: docs/README.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-maintenance-sweep.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-command-design.md
    resolution: modified
  - file: docs/behavior/capabilities/traceability/CAP-TRACE-code-entrypoints.md
    resolution: modified
  - file: docs/behavior/usecases/governance/UC-keep-the-living-spec-consistent.md
    resolution: modified
  - file: docs/behavior/usecases/governance/UC-run-a-maintenance-sweep.md
    resolution: modified
  - file: docs/direction/intents/delivery/adaptive-delegation.md
    resolution: modified
  - file: docs/direction/intents/distribution/essential-skill-invocation.md
    resolution: modified
  - file: docs/direction/intents/distribution/explicit-delegation.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/system/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/system/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/system/architecture/ARCH-07-deployment.md
    resolution: modified
formal_docs:
  design: "none: the existing bundle manifest and projection machinery implement the rename without a new mechanism"
  domain: "none: the eight opt-in skills keep their tasks and actor contracts"
  operations: "none: existing project and global sync operations still apply the preset and its overrides"
---

# Essential skill names

`CAP-DIST-essential-bundle` lists the eight user-only names from the manifest. The same prefix
appears in each skill directory, name field, description and combined invocation. The code sweep
and moonshot entrypoints now point to the renamed directories. Presets, role keys and managed
guidance paths stay unchanged.

The delivery and harness rules, use cases, architecture, intent examples and reference pages
now name the same skills as the callers in development and dispatch. Existing rule anchors stay
stable. The migration guide covers saved prompts, customized skills and global sync. Historical
agent names remain in the upgrade fixtures and in the source steps of the migration.
