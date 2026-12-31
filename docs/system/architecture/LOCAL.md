# devkit architecture overview

Developers and coding agents use one CLI. `devkit-dist` syncs bundles into the workspace.
The optional `devkit-agt` harness adds repository checks, delivery workflows and Git integration.

![The devkit CLI connects developers and coding agents to workspace skills, guidance, Git worktrees and commit gates.](assets/devkit-overview.svg)

## Where does a change belong?

- For system goals and the C4 context, start with `ARCH-01-introduction-and-goals` and
  `ARCH-03-context`. devkit records arc42 chapter 02 constraints in `ARCH-08-cross-cutting`,
  including layering, POSIX, Python and standard library boundaries alongside the Advisory Protocol.
- For a delivery choice, follow the lifecycle and execution modes in `ARCH-04-delivery-strategy`
  through `ARCH-04-1-ecosystem-boundaries` and `ARCH-04-2-delivery-policy`.
- Before changing a package, find its C4 container in `ARCH-05-1-containers` and its components
  in the subsystem SVG in `ARCH-05-2-components`. For plugin and sync changes, see
  `ARCH-05-3-command-plugins` and `ARCH-05-4-distribution-components`.
- To trace a worktree through its lifecycle, follow the Mermaid sequence in `ARCH-06-runtime-view`.
  For wheels, Git dependency sources and projected agent directories, see `ARCH-07-deployment`.

Under `CAP-DOCS-documentation-ownership`, architecture explains system responsibilities and constraints.
Keep local mechanisms in design and recovery procedures with their operational owners. For arc42
chapters 09 and 12, use the [decision ledger](../../direction/decisions/README.md) and
[glossary](../../reference/background/glossary.md).
