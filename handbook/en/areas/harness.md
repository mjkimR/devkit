---
sources:
  ARCH-08-1-agent-output: 2b2baaab9067f27b211e688778862e6e8e6dd458
  CAP-DLV-adaptive-development: c81fc2fb2004d06f5dc49a01d19160711973f49a
  CAP-DLV-delivery-workflows: 763e2f85ee52e8d5183811d72c72b795b4a08122
  CAP-GOV-spec-rules: 963361602636a489fd317ba47998cefbac5666c0
  CAP-HARN-agent-guidance: a691bcf13b2ce7cfaa4c12d6632ecc28cd566ce5
  CAP-HARN-command-design: f5c86e84c01fbc731c688a555c1929af4ac5dd7f
  CAP-HARN-command-mount: f0d2d107244c35c97e6b770930e45e2287c7c334
  CAP-HARN-isolated-execution: 1a2ca609816d9f6a5de82d78f3337bcace2baf75
title: Harness
---

# Harness

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

The harness gives an agent project rules, checks and ways to coordinate work. Start by reading `uv run devkit config show`. The shared `development.approach` determines which instructions apply. Installing a package leaves that choice in place.

## Choose a starting point

| Goal | Where to start |
| --- | --- |
| Work under `sdd` | Load `uv run devkit get-context spec` and enter `/spec` with the request. [Route a development request](../journeys/route-development-intent.md) explains how much planning the change needs. |
| Resume an SDD activity | Use `/spec-next` to locate active work and its next stage. Check `uv run devkit spec policy` for approval settings. |
| Iterate under `adaptive-dev` | Use [`/adaptive-dev`](../journeys/advance-an-idea.md) to coordinate tasks and keep the current product evidence. Existing SDD records still have their own checks. |
| Introduce SDD into a repository | Choose [gradual migration](../journeys/adopt-in-an-existing-repository.md) or [verify an adaptive product first](../journeys/adopt-sdd-from-adaptive-development.md). |

## Check what is installed

The `devkit-agt` package adds harness commands to the project executable. The `devkit-docs` and `devkit-spec` packages register their own command groups. Check them with `uv run devkit docs --version` and `uv run devkit spec --version`. The supported SDD setup also selects both `docs:core` and `spec:core`. A command can still answer after you deselect its bundle.

To inspect a rule finding, use `uv run devkit rules explain <RULE-id>`. For automation, match stable codes or request `--format json` where supported. Wording can change.

## Pick the right execution path

Run `uv run devkit rules check` for repository rules. For a native command that can run at a fixed commit while work continues, see [Execute an isolated command](../journeys/execute-an-isolated-command.md). For synchronous output in the current checkout, see [Compact command output](compact.md).

Before adding a wrapper, identify the caller and test the existing command from that caller's directory. With `devkit-catalog` installed, `uv run devkit add command-design` makes the [command design guidance](../journeys/design-command-entrypoints.md) available on demand.

## Sources

- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-HARN-command-mount](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-command-mount.md)
- [CAP-HARN-command-design](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-command-design.md)
- [CAP-HARN-isolated-execution](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-isolated-execution.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/governance/CAP-GOV-spec-rules.md)
- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/architecture/ARCH-08-1-agent-output.md)
