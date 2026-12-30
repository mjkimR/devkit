---
sources:
  CAP-HARN-command-design: 7488168382f9cabf10cedfea7cfab29ea92fce27
  UC-design-command-entrypoints: bb2bf8a8f1c45ded20ae3462b50f2fc2ad325ce0
title: Design necessary command entry points
---

# Design necessary command entry points

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

For a justfile recipe, CLI command or MCP tool, first check whether your caller already has a way to perform the operation. With `devkit-catalog` installed, select `uv run devkit add command-design`. Run `uv run devkit get-context command-design` and open the instruction at the listed path. Selection provides guidance without registering any commands.

1. Identify the operation, its caller and the existing execution path.
2. Reuse that path if it already serves the need. Add a wrapper or alias only for useful composition,
   a required execution context or a distinct caller contract.
3. Preserve established recipe names, keep commit checks fast and explicit, and avoid duplicate hook checks.
   Choose MCP operations by caller need rather than mirroring the entire CLI.
4. Implement the necessary addition under the project's conventions and verify it from the documented directory
   with the required tools. Each addition has a concrete purpose.

Removing an existing public command is a separate compatibility decision. A task that does not use a command
is no reason to remove it, and hypothetical future tasks do not justify placeholder commands.
For Python CLI implementation, see [Agent-first CLI toolkit](../areas/cli.md).

## Sources

- [CAP-HARN-command-design](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-command-design.md)
- [UC-design-command-entrypoints](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/harness/UC-design-command-entrypoints.md)
