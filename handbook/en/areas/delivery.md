---
sources:
  CAP-DLV-adaptive-development: 85fd8614744e2c3d762d8f3ec65aa41e113f0016
  CAP-DLV-adaptive-kernel: 4f932d53e520fe8fe34cad21510a214f0e7fb7ae
  CAP-DLV-agent-dispatch: 11003c361a29bb6de7dbc261e5c5207bf7facb02
  CAP-DLV-backlog-and-milestones: eb8ecaf3e72a33fe57b73f7c3a60e2e1828547a2
  CAP-DLV-cli-and-output: 7f63e3ffe2dc0a25b432b635a4ac00f92d57c5ff
  CAP-DLV-codex-dispatch: 6d6d9f07505bd00b7e8095e3e27f80a017b107a3
  CAP-DLV-deep-research: 8b1f88462f5f7b6741468724ec9655a19e16d006
  CAP-DLV-delivery-roles: 525dbc4a57c1b913698b1c5c4153ac2e2ac1fd45
  CAP-DLV-delivery-workflows: 24df8421f884de1af1a703ff3cefd0bb1228eff1
  CAP-DLV-design-exploration: 1fc1acf3a11236a76debe35b627609b8473abd9e
  CAP-DLV-human-interaction: 6384d5bc37f75c9b48a0d6a05b27fee07b5e2c26
  CAP-DLV-idea-discovery: 0d596896b5aff78905bea9b850a4e3f575276779
  CAP-DLV-maintenance-sweep: 76950c08378920e113c424b5c7d02baa62b74736
  CAP-DLV-pilot-debrief: fad344645f67fd6e08699bab7c56f1669807cefa
  CAP-DLV-project-policy: 9c1376afd7ba1e0e48731c1b3dc36ab5699bc3e9
  CAP-DLV-proposal-acceptance: 1983ef06561ffadf038ab30ae7be3b7e78efbfcc
  CAP-DLV-proposal-authoring: ef0c1488c532d3e179412550ad92c89fab5573b0
  CAP-DLV-proposal-handoff: e0e1d1878ef6bba2b7dfed4b6d449684204828a8
  CAP-DLV-proposal-planning: 2c9919f9ab7f1c266fd3b16b3cd2671be0104585
  CAP-DLV-release-handbook: e925ea890539690137e0ff12506a40e17afe9ac6
  CAP-DLV-sdd-baseline-adoption: f484d0aafde76d17eabe083bb1c92e58851f133e
  CAP-DLV-spec-bundles: 9de831ec11ad09c78f3423c05b8ae315f23b4860
  CAP-DLV-uiux-improvement: cfddd228a90279ea9489af7d30799fd3dda3fa1f
  CAP-DLV-workflow-definitions: 3eb1c6fb5ae155fe69b3aee6b82d13ecc9331173
  CAP-DLV-workflow-envelopes: 4845dc511b192cae5386746433a5e724475f8075
  CAP-DLV-workflow-orchestration: 9d43a87bf751384ae9685ad25c3e82cacaded331
title: Delivery
---

# Delivery

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Run `uv run devkit config show` to see the project's development approach and where it was set.
A new request inherits the project default (`sdd` unless configured otherwise).
The `devkit-development` package carries both entries. Select its bundle with `uv run devkit add development`,
then use `/spec` or `/adaptive-dev` to choose an approach for one new task.
The task keeps that choice when you resume it. Selecting the bundle leaves the project default unchanged.

## Route an SDD request

Start with `/spec`. Describe the result you want, what may change and how to check it.
For a new request, the agent can offer a playbook matching the operation and scope. You decide whether to use it.

| What needs deciding? | Where to start |
| --- | --- |
| The scope is settled and the existing contract covers the change. | A `session` keeps the report in the conversation or pull request. |
| The direction is clear and the change needs a written contract. | A `spec` defines the work and its acceptance criteria before implementation. |
| The direction is open. | A `proposal` lets you compare options and approve a direction before Development. |

Use `bugfix` for a defect against an agreed contract. Reproduce the failure and show the same check passing after the fix.
The agent confirms the cause before writing the fix and repairs the origin of a state that should never exist. See
[Drive development to integration](../journeys/drive-development-to-integration.md) for the evidence and scope steps.

Other work uses `feature`, including refactoring. A refactor across several areas usually needs a spec.
Activity effort (`low`, `medium` or `high`) sets the depth of review. Required checks still apply at every level.
If a change loosens a check, such as raising a limit or skipping a test, the reviewer verifies the reason and names the
change in the result. A reason that cannot be verified becomes a finding. Adaptive reviews follow the same rule.

## Queue work and settle a proposal

Work you want to start later goes into the repository Backlog as a neutral request under `docs/work/proposals/PROP-<slug>/`.
SDD and adaptive development share this Backlog. A request belongs to neither approach until pickup.
Use `/spec-next` to resume work or find a request or draft whose prerequisites are met.
To group proposals, put each exact proposal ID in the milestone’s `proposals` list.
Each proposal can belong to one milestone. Specs stay outside the list. Before closing a milestone,
check the delivered results, including those of proposals that have left the list.
If parts of a draft can ship and roll back independently, consider splitting it. Size is only an estimate.

At pickup, your explicit entry or the project default sets the approach.

| Approach | What pickup does |
| --- | --- |
| `sdd` | With the task's [verified continuation JSON](../journeys/route-development-intent.md) in `context`, `uv run devkit spec proposal new <slug> --from-queue --task-kind feature --task-context "$context"` turns the committed request into a formal draft in place. Use `--task-kind bugfix` for a defect. |
| `adaptive-dev` | The Host creates an Adaptive workspace at `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/spec.md` and retires the proposal in the same change. Work that starts immediately can skip the queue and the workspace. |

Pickup evidence in `pickup.yaml` keeps the original request and task. If another task already owns the request,
the Host reports the conflict and stops.

Before editing a formal draft, run `uv run devkit spec proposal check <slug>` to see whether Planning already owns it.
During [proposal Planning](../journeys/plan-and-hand-off-a-proposal.md), review the direction, evidence and preliminary
decision records on `plan-<slug>`. An eligible draft with no choices left to compare can take the direct acceptance
route after an eligibility check and review.

For an identified task, set `context` to its [verified continuation JSON](../journeys/route-development-intent.md).
Run `uv run devkit spec policy --task-context "$context"` to see who can make each decision. Each gate defaults to `ask`.
An `auto` setting delegates that decision to policy within the agreed scope.

| Gate | What it authorizes |
| --- | --- |
| `plan-accept` | Accept the direction. After Planning, `accept-plan` also integrates the reviewed plan. |
| `proposal-handoff` | Start Development on `dev-<slug>` and carry the proposal's decisions, materials and feedback into the spec and its supporting documents. |
| `dev-integration` | Land the verified result and perform the agreed cleanup. |

## Check progress and verify the result

For a spec started directly, `uv run devkit spec new <slug> --task-context "$context"` creates a Unit under `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`.
Add `--task-kind bugfix --task-context "$context"` for the defect workflow. It starts with `spec.md` alone.

For a proposal or spec, replace `<dir>` with its directory.

```bash
uv run devkit workflow show --unit <dir>
uv run devkit workflow next --unit <dir>
uv run devkit workflow next --view requests --unit <dir>
```

The first command shows the bound workflow. The second reports the first unmet stage and its checks.
The third isolates open requests. Reviews, questions and resolutions stay in separate records called envelopes.
If a worker asks a question, record the decision in an answer envelope. An unresolved problem or unanswered question
holds progress. See [Handle delivery problems and exceptions](../journeys/handle-delivery-problems-and-exceptions.md).

A spec can list tasks in sequence or group them into task waves in `tasks.md`.
For a wave, the orchestrator checks dependencies, assigns disjoint paths in one activity worktree and verifies the
combined changes. Dependent work starts from a committed handoff. The final wave must pass all required checks.
The Host can inspect a worker's committed changes with `uv run devkit spec worker inspect` before accepting them.

Before integrating a spec, check the implementation against the Living Spec.
Record how each affected contract was reconciled in `reconcile.md`. If a merge reports `verification=pending`, run the remaining checks against the
landed result. See [Drive development to integration](../journeys/drive-development-to-integration.md).

## Work in adaptive development

Start with `/adaptive-dev`. The Host coordinates experiments, assigns bounded tasks and checks what users can
actually do. An [adaptive extension](../journeys/extend-adaptive-development.md) can add roles, checks and
document targets. To inspect the effective plan, run these commands with the batch's starting revision.

```bash
uv run devkit adaptive extensions show
uv run devkit adaptive plan --tier batch --base <rev>
```

These commands describe the work. The Host runs the checks. At the task tier, the Host audits each writer's
changes against the assigned boundary and runs the applicable checks. At the batch tier, the Host verifies the
combined result, chooses any further review and updates the project documents and `.devkit/adaptive-dev.md`.
Run `uv run devkit adaptive context check` to check the current record.

An Adaptive workspace taken from the Backlog can be paused and resumed under its original task. On completion, it
retains the verified outcome and evidence. If you return unfinished work, the attempt stays as history and a new
queued request carries the remaining scope.

For a goal too large for one batch, the Host can split the work into a batch sequence.
Each batch passes its checks before the next builds on it. The final review covers the whole sequence.

To change the project default from adaptive development to SDD, request [SDD baseline adoption](../journeys/adopt-sdd-from-adaptive-development.md).
The project stays in adaptive development while you verify retained behavior and decide whether to activate SDD.

## Choose an optional tool

| Goal | Entry |
| --- | --- |
| Clarify an idea or compare evidence | `/discovery` refines an idea in conversation. `/deep-research` retains sourced results under `docs/reference/materials/`. |
| Explore a mechanism or improve an interface | `/design-explore` compares designs. `/app-uiux-improve` can implement an approved interface change. |
| Compare agents’ answers | With `devkit-dispatch`, a separate `acpx` runtime and installed targets, `devkit dispatch compare` sends the same input to each target. Use `devkit dispatch status` to inspect saved results, including partial output. |
| Delegate to a headless Codex session | With `devkit-dispatch`, `devkit codex status` lists live runs. An Antigravity lead can use `/orchestrate-codex` through the user's global devkit tool. |
| Inspect maintenance costs | [Run a maintenance sweep](../journeys/run-a-maintenance-sweep.md) with `/kit-code-sweep`. You decide on verified findings in one round. Applying changes is a separate task. |
| Understand friction in a session | [Debrief the session](../journeys/debrief-an-agent-session.md) with `/pilot-debrief`. Use `/pilot-debrief start` to collect observations as you work. |

During release preparation, request `devkit-dev/handbook` to refresh these pages from the Living Spec.
Each page identifies the release it describes.

## Sources

- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-DLV-agent-dispatch](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-agent-dispatch.md)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-backlog-and-milestones.md)
- [CAP-DLV-cli-and-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-cli-and-output.md)
- [CAP-DLV-codex-dispatch](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-codex-dispatch.md)
- [CAP-DLV-deep-research](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-deep-research.md)
- [CAP-DLV-delivery-roles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-design-exploration](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-design-exploration.md)
- [CAP-DLV-human-interaction](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-human-interaction.md)
- [CAP-DLV-idea-discovery](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-idea-discovery.md)
- [CAP-DLV-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-maintenance-sweep.md)
- [CAP-DLV-pilot-debrief](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-pilot-debrief.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-proposal-acceptance](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-acceptance.md)
- [CAP-DLV-proposal-authoring](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-authoring.md)
- [CAP-DLV-proposal-handoff](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-handoff.md)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md)
- [CAP-DLV-release-handbook](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-release-handbook.md)
- [CAP-DLV-sdd-baseline-adoption](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-spec-bundles.md)
- [CAP-DLV-uiux-improvement](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-uiux-improvement.md)
- [CAP-DLV-workflow-definitions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-definitions.md)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-envelopes.md)
- [CAP-DLV-workflow-orchestration](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-orchestration.md)
