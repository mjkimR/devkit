---
sources:
  ARCH-08-1-agent-output: 2b2baaab9067f27b211e688778862e6e8e6dd458
  CAP-DLV-adaptive-development: 6ea997298493339e10854c4083cc7bac51830c2f
  CAP-DLV-delivery-workflows: 49e557377a0aff8ba29a9c83a2534cbc0c1dc67d
  CAP-GOV-spec-rules: bb7fc28bb358debab053a40df2f16a57279a42e3
  CAP-HARN-agent-guidance: 3452c085bf2520803ece39b59d882837513ff294
  CAP-HARN-command-design: f5c86e84c01fbc731c688a555c1929af4ac5dd7f
  CAP-HARN-command-mount: 9b5ce0832e0c0fab87c54ce60a7b076bddfc85ef
  CAP-HARN-isolated-execution: 1a2ca609816d9f6a5de82d78f3337bcace2baf75
title: Harness
---

# Harness

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

The harness gives an agent project rules, checks and ways to coordinate work. Start by reading `uv run devkit config show`. The shared `development.approach` sets the default for new tasks. With the `development` bundle selected, you can choose `/spec` or `/adaptive-dev` for a new request under either default. When you resume a task, its original approach still applies.

## Choose a starting point

| Goal | Where to start |
| --- | --- |
| Work under `sdd` | Load `uv run devkit get-context development`, read `.devkit/managed/development/context/sdd.md` and enter `/spec` with the request. [Route a development request](../journeys/route-development-intent.md) explains how much planning the change needs. |
| Resume an SDD activity | Use `/spec-next` to locate active work and its next stage. Check approval settings with `uv run devkit spec policy --task-context "$context"` using the task’s verified continuation JSON. |
| Iterate under `adaptive-dev` | Load the same bundle context, read `.devkit/managed/development/context/adaptive-dev.md` and use [`/adaptive-dev`](../journeys/advance-an-idea.md) to coordinate tasks and keep the current product evidence. Existing SDD records still have their own checks. |
| Introduce SDD into a repository | Choose [gradual migration](../journeys/adopt-in-an-existing-repository.md) or [verify an adaptive product first](../journeys/adopt-sdd-from-adaptive-development.md). |

## Check what is installed

The `devkit-agt` package adds harness commands to the project executable. The `devkit-docs` package registers `devkit docs`, and `devkit-development` registers both `devkit spec` and `devkit adaptive`. Check them with `uv run devkit docs --version` and `uv run devkit spec --version`. The second command keeps the `devkit-spec` label and prints the installed `devkit-development` version. The supported SDD setup also selects both `docs:core` and `development:core`. Sync selects `docs:core` automatically. Add the other with `uv run devkit add development`. A command can still answer after you deselect its bundle.

To inspect a rule finding, use `uv run devkit rules explain <RULE-id>`. For automation, match stable codes or request `--format json` where supported. Wording can change.

## Pick the right execution path

Run `uv run devkit rules check` for repository rules. For a native command that can run at a fixed commit while work continues, see [Execute an isolated command](../journeys/execute-an-isolated-command.md). For synchronous output in the current checkout, see [Compact command output](compact.md).

Before adding a wrapper, identify the caller and test the existing command from that caller's directory. With `devkit-catalog` installed, `uv run devkit add command-design` makes the [command design guidance](../journeys/design-command-entrypoints.md) available on demand.

## Sources

- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-HARN-command-mount](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/harness/CAP-HARN-command-mount.md)
- [CAP-HARN-command-design](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/harness/CAP-HARN-command-design.md)
- [CAP-HARN-isolated-execution](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/harness/CAP-HARN-isolated-execution.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/governance/CAP-GOV-spec-rules.md)
- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/architecture/ARCH-08-1-agent-output.md)
