---
sources:
  CAP-DLV-adaptive-development: c81fc2fb2004d06f5dc49a01d19160711973f49a
  CAP-DLV-adaptive-kernel: e83e87b0e570268a1c6007fb02e8b15c98e1dfe1
  CAP-DLV-backlog-and-milestones: 9dd2e32e6ad9daf1dedabc814436cfdfa9b6001e
  CAP-DLV-cli-and-output: a542fe8ed6335611b8a6fc8325fbe2595636e2f5
  CAP-DLV-codex-dispatch: fd9dd5c64f30badc7995b3d5f4b9beacabea176b
  CAP-DLV-deep-research: 92f513c6b44562df8b3a323d3e5c15768c519c8d
  CAP-DLV-delivery-roles: ee2222927fecde7404ca2aff9d5f14e86450d834
  CAP-DLV-delivery-workflows: 763e2f85ee52e8d5183811d72c72b795b4a08122
  CAP-DLV-design-exploration: 661a99cefd64ea0f54055d681df0cc39e0913674
  CAP-DLV-human-interaction: 6497cb8c2424af729974b423a79d66797c42f5ee
  CAP-DLV-idea-discovery: abb5769310af28c507d4aae779c362309d6a9210
  CAP-DLV-maintenance-sweep: 173b84b70c9b9e5eba2dcd53a5745da91d977355
  CAP-DLV-pilot-debrief: a2f90f72144d089f0f162f069da4a3316fede3fd
  CAP-DLV-project-policy: 033ce0656085cdb1553fe12e58a342150a8936e3
  CAP-DLV-proposal-acceptance: 439c1b1929b1332d15d20360c6b60d579d8eb369
  CAP-DLV-proposal-authoring: 670d8c5bcace11d4d906ba95bb1ec2820c3ccbe6
  CAP-DLV-proposal-handoff: 79a5afb044926f7b147ff604f7f318850337a89f
  CAP-DLV-proposal-planning: 5d74c8a314dffda1a0c218c003c7d8572d0ff69d
  CAP-DLV-release-handbook: c1a06e94c66b2be876f1bd4a94571441ca0df523
  CAP-DLV-sdd-baseline-adoption: 13a49ca1f1c122eb654b8e90a148a94d743cb1d2
  CAP-DLV-spec-bundles: 9be490362fa5fbd97ba1519a8fa42cc0b01b4c1f
  CAP-DLV-uiux-improvement: bd1ed59d90b0ba2e7fd70c7faaeb7b0f1695fa25
  CAP-DLV-workflow-definitions: cf1a3dc5d0254ca542ce66ef72aba4aa32fae137
  CAP-DLV-workflow-envelopes: 02b74f19afef4c57f968db5301b55d3fecbe6ea2
  CAP-DLV-workflow-orchestration: b5bd6f259da0ab3d7c5a7fa322a7c709caf25abc
title: Delivery
---

# Delivery

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Run `uv run devkit config show` to see the project's development approach and where it was set.
The default is `sdd`. A project that selects `adaptive-dev` can keep using it indefinitely.
Installing a bundle leaves this choice unchanged.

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

Run `uv run devkit spec policy` to see who can make each decision. Each gate defaults to `ask`.
An `auto` setting delegates that decision to policy within the agreed scope.

| Gate | What it authorizes |
| --- | --- |
| `plan-accept` | Accept the direction. After Planning, `accept-plan` also integrates the reviewed plan. |
| `proposal-handoff` | Start Development on `dev-<slug>` and carry the proposal's decisions, materials and feedback into the spec and its supporting documents. |
| `dev-integration` | Land the verified result and perform the agreed cleanup. |

## Check progress and verify the result

For a spec started directly, `uv run devkit spec new <slug>` creates a Unit under `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/`.
Add `--task-kind bugfix` for the defect workflow. It starts with `spec.md` alone.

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

Before integration, check the implementation against the Living Spec and record how each affected contract was
reconciled in `reconcile.md`. If a merge reports `verification=pending`, run the remaining checks against the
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

To switch approaches, request [SDD baseline adoption](../journeys/adopt-sdd-from-adaptive-development.md).
The project stays in adaptive development while you verify retained behavior and decide whether to activate SDD.

## Choose an optional tool

| Goal | Entry |
| --- | --- |
| Clarify an idea or compare evidence | `/discovery` refines an idea in conversation. `/deep-research` retains sourced results under `docs/materials/`. |
| Explore a mechanism or improve an interface | `/design-explore` compares designs. `/app-uiux-improve` can implement an approved interface change. |
| Delegate to a headless Codex session | With `devkit-dispatch`, `devkit codex status` lists live runs. An Antigravity lead can use `/orchestrate-codex` through the user's global devkit tool. |
| Inspect maintenance costs | [Run a maintenance sweep](../journeys/run-a-maintenance-sweep.md) with `/code-sweep`. You decide on verified findings in one round. Applying changes is a separate task. |
| Understand friction in a session | [Debrief the session](../journeys/debrief-an-agent-session.md) with `/pilot-debrief`. Use `/pilot-debrief start` to collect observations as you work. |

During release preparation, request `devkit-dev/handbook` to refresh these pages from the Living Spec.
Each page identifies the release it describes.

## Sources

- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-adaptive-kernel](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md)
- [CAP-DLV-cli-and-output](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-cli-and-output.md)
- [CAP-DLV-codex-dispatch](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-codex-dispatch.md)
- [CAP-DLV-deep-research](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-deep-research.md)
- [CAP-DLV-delivery-roles](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-delivery-roles.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-design-exploration](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-design-exploration.md)
- [CAP-DLV-human-interaction](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-human-interaction.md)
- [CAP-DLV-idea-discovery](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-idea-discovery.md)
- [CAP-DLV-maintenance-sweep](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md)
- [CAP-DLV-pilot-debrief](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-pilot-debrief.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-proposal-acceptance](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md)
- [CAP-DLV-proposal-authoring](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-proposal-authoring.md)
- [CAP-DLV-proposal-handoff](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-proposal-handoff.md)
- [CAP-DLV-proposal-planning](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-proposal-planning.md)
- [CAP-DLV-release-handbook](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-release-handbook.md)
- [CAP-DLV-sdd-baseline-adoption](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-spec-bundles.md)
- [CAP-DLV-uiux-improvement](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-uiux-improvement.md)
- [CAP-DLV-workflow-definitions](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-workflow-definitions.md)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md)
- [CAP-DLV-workflow-orchestration](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md)
