---
sources:
  CAP-DLV-adaptive-development: 679286604a1da860ca389dfc544d262609c0e042
  CAP-DLV-adaptive-kernel: 0628f0493714132bebb3a1721d72546c41275a33
  CAP-DLV-agent-dispatch: 143c9d3e65f140911dbcb19137a7ce4c82fa8e9a
  CAP-DLV-backlog-and-milestones: b018d37c63963777403607c3036018b50bd87876
  CAP-DLV-cli-and-output: a542fe8ed6335611b8a6fc8325fbe2595636e2f5
  CAP-DLV-codex-dispatch: fd9dd5c64f30badc7995b3d5f4b9beacabea176b
  CAP-DLV-deep-research: 302376bed07528e98d35fac20615c3f79f8755d7
  CAP-DLV-delivery-roles: 771ced855e6422ff52855f608993d41b21177240
  CAP-DLV-delivery-workflows: add4b30e63c2da9de4df0668b2708e8b7dd952ca
  CAP-DLV-design-exploration: 1fc1acf3a11236a76debe35b627609b8473abd9e
  CAP-DLV-human-interaction: 6497cb8c2424af729974b423a79d66797c42f5ee
  CAP-DLV-idea-discovery: 0d596896b5aff78905bea9b850a4e3f575276779
  CAP-DLV-maintenance-sweep: 5579dc488954595babc46c4fc3a920407af1fe38
  CAP-DLV-pilot-debrief: a2f90f72144d089f0f162f069da4a3316fede3fd
  CAP-DLV-project-policy: e0b778c37877dfb38c658fcb38676995fb698db2
  CAP-DLV-proposal-acceptance: 34a6d98588f97677845271f148d768ca09ba5fe4
  CAP-DLV-proposal-authoring: f405757ed773afec823df14bf1037e5c3fb0239a
  CAP-DLV-proposal-handoff: 7757167727f68a7721df4ddeb64ddc125f626368
  CAP-DLV-proposal-planning: ed2333ab6258d5f0661ad40857916ac06a7fce7a
  CAP-DLV-release-handbook: c1a06e94c66b2be876f1bd4a94571441ca0df523
  CAP-DLV-sdd-baseline-adoption: 13a49ca1f1c122eb654b8e90a148a94d743cb1d2
  CAP-DLV-spec-bundles: 4c1c025599e83c98c13b67c5260b6fbdf3298df6
  CAP-DLV-uiux-improvement: 6fb0c6e1f2511001248bb8178075fbbb60f44116
  CAP-DLV-workflow-definitions: cf1a3dc5d0254ca542ce66ef72aba4aa32fae137
  CAP-DLV-workflow-envelopes: 02b74f19afef4c57f968db5301b55d3fecbe6ea2
  CAP-DLV-workflow-orchestration: b5bd6f259da0ab3d7c5a7fa322a7c709caf25abc
title: Delivery
---

# Delivery

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `51ea5f162788`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Run `uv run devkit config show` to see the project's development approach and where it was set.
A new request inherits the project default (`sdd` unless configured otherwise).
With the corresponding skill available, use `/spec` or `/adaptive-dev` to choose an approach for one new task.
The task keeps that choice when you resume it. Installing a bundle leaves the project default unchanged.

## Route an SDD request

Start with `/spec`. Describe the result you want, what may change and how to check it.
For a new request, the agent can offer a playbook matching the operation and scope. You decide whether to use it.

| What needs deciding? | Where to start |
| --- | --- |
| The scope is settled and the existing contract covers the change. | A `session` keeps the report in the conversation or pull request. |
| The direction is clear and the change needs a written contract. | A `spec` defines the work and its acceptance criteria before implementation. |
| The direction is open. | A `proposal` lets you compare options and approve a direction before Development. |

Use `bugfix` for a defect against an agreed contract. Reproduce the failure and show the same check passing after the fix.
Other work uses `feature`, including refactoring. A refactor across several areas usually needs a spec.
Activity effort (`low`, `medium` or `high`) sets the depth of review. Required checks still apply at every level.

## Queue work and settle a proposal

Work you want to start later goes into the repository Backlog as a draft under `docs/proposals/PROP-<slug>/`.
Use `/spec-next` to resume work or find a draft whose prerequisites are met.
Milestones group related work. You decide when to activate, close or drop one.
If parts of a draft can ship and roll back independently, consider splitting it. Size is only an estimate.

Before editing a draft, run `uv run devkit spec proposal check <slug>` to see whether Planning already owns it.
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
combined result, obtains an independent review and updates the project documents and `.devkit/adaptive-dev.md`.
Run `uv run devkit adaptive context check` to check the current record.

For a goal too large for one batch, the Host can split the work into a batch sequence.
Each batch passes its checks before the next builds on it. The final review covers the whole sequence.

To change the project default from adaptive development to SDD, request [SDD baseline adoption](../journeys/adopt-sdd-from-adaptive-development.md).
The project stays in adaptive development while you verify retained behavior and decide whether to activate SDD.

## Choose an optional tool

| Goal | Entry |
| --- | --- |
| Clarify an idea or compare evidence | `/discovery` refines an idea in conversation. `/deep-research` retains sourced results under `docs/materials/`. |
| Explore a mechanism or improve an interface | `/design-explore` compares designs. `/app-uiux-improve` can implement an approved interface change. |
| Compare agents’ answers | With `devkit-dispatch`, a separate `acpx` runtime and installed targets, `devkit dispatch compare` sends the same input to each target. Use `devkit dispatch status` to inspect saved results, including partial output. |
| Delegate to a headless Codex session | With `devkit-dispatch`, `devkit codex status` lists live runs. An Antigravity lead can use `/orchestrate-codex` through the user's global devkit tool. |
| Inspect maintenance costs | [Run a maintenance sweep](../journeys/run-a-maintenance-sweep.md) with `/code-sweep`. You decide on verified findings in one round. Applying changes is a separate task. |
| Understand friction in a session | [Debrief the session](../journeys/debrief-an-agent-session.md) with `/pilot-debrief`. Use `/pilot-debrief start` to collect observations as you work. |

During release preparation, request `devkit-dev/handbook` to refresh these pages from the Living Spec.
Each page identifies the release it describes.

## Sources

- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-DLV-agent-dispatch](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-agent-dispatch.md)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md)
- [CAP-DLV-cli-and-output](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-cli-and-output.md)
- [CAP-DLV-codex-dispatch](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-codex-dispatch.md)
- [CAP-DLV-deep-research](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-deep-research.md)
- [CAP-DLV-delivery-roles](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-delivery-roles.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-design-exploration](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-design-exploration.md)
- [CAP-DLV-human-interaction](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-human-interaction.md)
- [CAP-DLV-idea-discovery](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-idea-discovery.md)
- [CAP-DLV-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md)
- [CAP-DLV-pilot-debrief](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-pilot-debrief.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-proposal-acceptance](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md)
- [CAP-DLV-proposal-authoring](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-proposal-authoring.md)
- [CAP-DLV-proposal-handoff](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-proposal-handoff.md)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-proposal-planning.md)
- [CAP-DLV-release-handbook](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-release-handbook.md)
- [CAP-DLV-sdd-baseline-adoption](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-spec-bundles.md)
- [CAP-DLV-uiux-improvement](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-uiux-improvement.md)
- [CAP-DLV-workflow-definitions](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-workflow-definitions.md)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md)
- [CAP-DLV-workflow-orchestration](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md)
