---
sources:
  ARCH-08-1-agent-output: 2b2baaab9067f27b211e688778862e6e8e6dd458
  CAP-DLV-adaptive-development: 679286604a1da860ca389dfc544d262609c0e042
  CAP-DLV-delivery-workflows: add4b30e63c2da9de4df0668b2708e8b7dd952ca
  CAP-GOV-spec-rules: fdfa872d0f6130afd23e09f8d744387d3f041dfd
  CAP-HARN-agent-guidance: 8d921bfabf5bbce0c87e5cc36ea1204d47b43c3b
  CAP-HARN-command-design: f5c86e84c01fbc731c688a555c1929af4ac5dd7f
  CAP-HARN-command-mount: 4da078c7d21d22a24c58ec609db50d357f67a6d8
  CAP-HARN-isolated-execution: 1a2ca609816d9f6a5de82d78f3337bcace2baf75
title: Harness
---

# Harness

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `334f10096f62`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

The harness gives an agent project rules, checks and ways to coordinate work. Start by reading `uv run devkit config show`. The shared `development.approach` sets the default for new tasks. With the corresponding skill available, you can choose `/spec` or `/adaptive-dev` for a new request under either default. When you resume a task, its original approach still applies.

## Choose a starting point

| Goal | Where to start |
| --- | --- |
| Work under `sdd` | Load `uv run devkit get-context spec` and enter `/spec` with the request. [Route a development request](../journeys/route-development-intent.md) explains how much planning the change needs. |
| Resume an SDD activity | Use `/spec-next` to locate active work and its next stage. Check approval settings with `uv run devkit spec policy --task-context "$context"` using the task’s verified continuation JSON. |
| Iterate under `adaptive-dev` | Use [`/adaptive-dev`](../journeys/advance-an-idea.md) to coordinate tasks and keep the current product evidence. Existing SDD records still have their own checks. |
| Introduce SDD into a repository | Choose [gradual migration](../journeys/adopt-in-an-existing-repository.md) or [verify an adaptive product first](../journeys/adopt-sdd-from-adaptive-development.md). |

## Check what is installed

The `devkit-agt` package adds harness commands to the project executable. The `devkit-docs` and `devkit-spec` packages register their own command groups. Check them with `uv run devkit docs --version` and `uv run devkit spec --version`. The supported SDD setup also selects both `docs:core` and `spec:core`. A command can still answer after you deselect its bundle.

To inspect a rule finding, use `uv run devkit rules explain <RULE-id>`. For automation, match stable codes or request `--format json` where supported. Wording can change.

## Pick the right execution path

Run `uv run devkit rules check` for repository rules. For a native command that can run at a fixed commit while work continues, see [Execute an isolated command](../journeys/execute-an-isolated-command.md). For synchronous output in the current checkout, see [Compact command output](compact.md).

Before adding a wrapper, identify the caller and test the existing command from that caller's directory. With `devkit-catalog` installed, `uv run devkit add command-design` makes the [command design guidance](../journeys/design-command-entrypoints.md) available on demand.

## Sources

- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-HARN-command-mount](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/harness/CAP-HARN-command-mount.md)
- [CAP-HARN-command-design](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/harness/CAP-HARN-command-design.md)
- [CAP-HARN-isolated-execution](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/harness/CAP-HARN-isolated-execution.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/governance/CAP-GOV-spec-rules.md)
- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/architecture/ARCH-08-1-agent-output.md)
