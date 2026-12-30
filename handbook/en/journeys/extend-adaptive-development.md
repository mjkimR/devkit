---
sources:
  CAP-DLV-adaptive-development: 85fd8614744e2c3d762d8f3ec65aa41e113f0016
  CAP-DLV-adaptive-kernel: 4f932d53e520fe8fe34cad21510a214f0e7fb7ae
  UC-extend-adaptive-development: 9e41543ab859370ce232044abcdfb2f2bd8c01ba
title: Extend adaptive development with a domain bundle
---

# Extend adaptive development with a domain bundle

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

A game project might need a playtest before it accepts changes to its engine. Put that review in an adaptive
extension so projects can reuse it by selecting your domain bundle alongside `development`. Install
`devkit-development` where you test and use the bundle.

## Check the bundle before syncing

1. Ship `adaptive/extension.toml` as a `document` asset. For example, declare a `play-critic` role backed by a
   subagent in your bundle and list it in a `playtest` gate. To narrow the kernel's `implementer` role, supply a
   role file under a distinct ID that extends it.
2. Declare which paths need each task and batch check. Add any documents the coordinator reads at entry,
   paths reserved for the Host and headings to carry into the next session.
3. Run `devkit adaptive extensions check --bundle <dir> --resolve-commands` against the bundle source.
   Pin the expected plans in the bundle's tests. For the game example, try
   `devkit adaptive plan --bundle <dir> --tier gate:playtest --paths src/engine/`. Repeat with `task` and `batch`.
   You can inspect these plans under either project default.
   The coordinator runs the listed checks and assigns the roles during adaptive work.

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

- [UC-extend-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-extend-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md)
