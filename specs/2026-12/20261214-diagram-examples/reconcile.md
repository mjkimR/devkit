---
reconcile_id: REC-diagram-examples
status: resolved
targets:
  - file: docs/architecture/README.md
    resolution: modified
  - file: docs/architecture/assets/devkit-overview.svg
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/assets/devkit-components.svg
    resolution: modified
  - file: docs/architecture/ARCH-06-runtime-view.md
    resolution: modified
  - file: docs/usecases/README.md
    resolution: modified
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
formal_docs:
  design: "none: The two SVGs and Mermaid blocks do not change a repository mechanism or data format."
  domain: "none: The diagrams follow the existing package roles and delivery lifecycles without changing any concept."
  operations: "none: The worktree sequence illustrates existing transitions and adds no diagnostic or recovery step."
---

# Reconciliation for `SPEC-diagram-examples`

## Architecture

The root and architecture READMEs use the same local overview. The component SVG in `ARCH-05-2-components`
replaces the inline map and preserves the provider relationships. The added sequence in `ARCH-06-runtime-view`
follows the documented worktree lifecycle. The chapter text remains the source for package boundaries and runtime
actions. The review checked both image paths and XML against the implementation at 23e1e6a10.

## Delivery and authoring

The use case index identifies `UC-plan-and-hand-off-a-proposal` and `UC-drive-development-to-integration`.
Their sequences illustrate approval and handoff points from the numbered scenarios. No step, extension, permission
or postcondition changed. All four chapters and scenarios are active and contain no planned rules.

The docs bundle instructions, template hint and seed guidance explain optional choices locally. The four public
links lead to the two devkit indexes. The bundle contains no new example assets. The receipt reflects the synced
instructions and template. These changes add no capability contract or code entrypoint. No work was deferred.

Entrypoint derivation proposed eight pairs. The README, instructions, seed and template describe authoring and
implement neither delivery scenario, so neither use case gains an entrypoint.
