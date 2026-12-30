---
sources:
  ARCH-08-1-agent-output: 35a38a8e1b109cc0767ef01b1f5c0f1af72f7af3
  CAP-DLV-adaptive-development: 85fd8614744e2c3d762d8f3ec65aa41e113f0016
  CAP-DLV-delivery-workflows: 24df8421f884de1af1a703ff3cefd0bb1228eff1
  CAP-GOV-spec-rules: 03f9a6b53b1f069a887f2be0db0740e960f85037
  CAP-HARN-agent-guidance: 0a59d0863f541e23c71a093754abfad8e925f715
  CAP-HARN-command-design: 7488168382f9cabf10cedfea7cfab29ea92fce27
  CAP-HARN-command-mount: ac91ba5963dabe8071fa28e49918ece5ab0725d1
  CAP-HARN-isolated-execution: 66f21abc29b6ca7ae56649ab93a0fc3a7c0c49f5
  CAP-HARN-shared-code: 69e37f4d4ea9dfc9987c470d38b4d5ae4e91644d
title: Harness
---

# Harness

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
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

## Find code to reuse

Before adding a helper, open the shared code map with `uv run devkit shared map --for <directory>`.
Add `--topic <name>` to compare each shared symbol’s `USE_WHEN` and `NOT_WHEN` notes.
Read the implementation to check inputs, errors and side effects. If no topic fits, try `--functions`.
Select `harness:shared-code` to check markers and flag duplicate Python functions.

## Pick the right execution path

Run `uv run devkit rules check` for repository rules. For a native command that can run at a fixed commit while work continues, see [Execute an isolated command](../journeys/execute-an-isolated-command.md). For synchronous output in the current checkout, see [Compact command output](compact.md).

Before adding a wrapper, identify the caller and test the existing command from that caller's directory. With `devkit-catalog` installed, `uv run devkit add command-design` makes the [command design guidance](../journeys/design-command-entrypoints.md) available on demand.

## Sources

- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-HARN-command-mount](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-command-mount.md)
- [CAP-HARN-command-design](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-command-design.md)
- [CAP-HARN-isolated-execution](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-isolated-execution.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md)
- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md)
- [CAP-HARN-shared-code](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/harness/CAP-HARN-shared-code.md)
