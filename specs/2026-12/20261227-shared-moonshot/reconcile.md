---
reconcile_id: REC-shared-moonshot
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/system/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-4-distribution-components.md
    resolution: modified
  - file: docs/system/architecture/ARCH-07-deployment.md
    resolution: modified
formal_docs:
  design: "none: the two manifests reuse existing bundle projection with no runtime or persisted format change"
  domain: "none: moonshot remains an existing subagent and uses the existing distinct skill and bundle identities"
  operations: "none: ordinary add, remove and sync retain their existing recovery procedures"
---

# Shared moonshot exploration

The essential and moonshot manifests, caller guidance and skill define the selection and competition
in `CAP-DIST-essential-bundle`. The standalone copy is compared byte for byte.
`CAP-DIST-content-packages` and the architecture inventory describe both registrations in the same wheel.
The subagent contract in `CAP-DIST-agent-projections` retains the host settings and adds the designer's outputs.
`CAP-DLV-proposal-planning` uses one design call without changing its triggers, classification or record.
The single-call path also covers delegation, orchestration and product review. No planned rules or model changes apply.

The wheel README, installation recommendations and references explain project and global selection.
Default sync, explicit selection, removal and isolated global installation preserved the existing designer.
No new permission, release migration or deferred deliverable is required.
