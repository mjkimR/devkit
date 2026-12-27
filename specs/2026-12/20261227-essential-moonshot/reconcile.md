---
reconcile_id: REC-essential-moonshot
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
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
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
  design: "none: the existing essential manifest and skill layout reuse the current projection mechanism"
  domain: "none: renaming a registered asset changes no domain definition or persisted schema"
  operations: "none: the existing remove, add and sync procedures still apply to managed installations"
---

# Essential moonshot selection

`CAP-DIST-essential-bundle` and `CAP-DIST-content-packages` reflect the single entry point in
`bundles/devkit-essential/pyproject.toml` and the skill and role in the essential manifest.
Architecture inventories retain the same wheel and preset boundaries.
`CAP-DIST-agent-projections` follows the renamed file and unchanged host settings.
`CAP-HARN-agent-guidance` and `CAP-DLV-proposal-planning` match the caller instructions for the renamed role.
The skill copy still matches the default managed guidance. No planned rule, model or decision changes.

The migration guide covers custom role settings and removal of a former separate selection.
Project and global upgrade probes used isolated temporary roots and checked both native paths,
the co-installed skills and a clean second sync. Selection is still explicit for the skills.
The package README and installation and reference guides describe both presets. No deferred scope.
