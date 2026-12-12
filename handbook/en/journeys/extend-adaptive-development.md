---
sources:
  CAP-DLV-adaptive-development: c81fc2fb2004d06f5dc49a01d19160711973f49a
  CAP-DLV-adaptive-kernel: e83e87b0e570268a1c6007fb02e8b15c98e1dfe1
  UC-extend-adaptive-development: 8ac199b8f00c82fd21e22f95d6f440bc522543c5
title: Extend adaptive development with a domain bundle
---

# Extend adaptive development with a domain bundle

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

A game project might need a playtest before it accepts changes to its engine. Put that review in an adaptive
extension so projects can reuse it by selecting your domain bundle alongside `adaptive-dev`. Install
`devkit-adaptive` where you test and use the bundle.

## Check the bundle before syncing

1. Ship `adaptive/extension.toml` as a `document` asset. For example, declare a `play-critic` role backed by a
   subagent in your bundle and list it in a `playtest` gate. To narrow the kernel's `implementer` role, supply a
   role file under a distinct ID that extends it.
2. Declare which paths need each task and batch check. Add any documents the coordinator reads at entry,
   paths reserved for the Host and headings to carry into the next session.
3. Run `devkit adaptive extensions check --bundle <dir> --resolve-commands` against the bundle source.
   Pin the expected plans in the bundle's tests. For the game example, try
   `devkit adaptive plan --bundle <dir> --tier gate:playtest --paths src/engine/`. Repeat with `task` and `batch`.
   A plan lists the work. The coordinator runs the checks and assigns the roles.

## Check the consuming project

In a project using adaptive development, select the bundle and sync. Add the project's full verification as a
batch check under `[tool.devkit-adaptive]` in `.devkit/config.toml`. Run `devkit adaptive extensions show` to see
the combined roles, checks and routes. If `ADAPTIVE_EXTENSION_CONFLICT` names two sources, rename the conflicting
entry or disable the bundle entry in the project.

The coordinator audits each task and runs the matching checks. It calls the playtest gate when a route or its own
judgment calls for it. Before landing, check the combined work, review the document targets and run
`devkit adaptive context check` after updating `.devkit/adaptive-dev.md` with the required headings and the
work commit's hexadecimal ID on the `Source:` line.

## Sources

- [UC-extend-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/delivery/UC-extend-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
