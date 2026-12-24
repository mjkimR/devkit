---
sources:
  CAP-DIST-sync-and-transactions: 8d3dcc27372c84a5957c48e4449a7bc1e0e15931
  CAP-DLV-backlog-and-milestones: 825857a178f18687f9de0b75a098a7611e42f7a8
  CAP-DLV-delivery-workflows: 49e557377a0aff8ba29a9c83a2534cbc0c1dc67d
  CAP-DLV-project-policy: e5492926f23dd543a038e9c30bccae3d6e666a9c
  CAP-DLV-spec-bundles: bd5de3d10c15cf096451e338712ab62ebfe49d5f
  CAP-HARN-agent-guidance: 3452c085bf2520803ece39b59d882837513ff294
  CAP-WT-task-worktrees: 81b3708b63b131ece97b7a43189300a8d709ea34
  UC-route-development-intent: 7aaf1d3aa81447a42962953e5a4e3d8347332bcc
title: Route a development request
---

# Route a development request

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Describe the outcome to use the project default. Check it with `uv run devkit config show`.
The default development approach is `sdd`. To choose for one new task, use `/spec <intent>` for SDD
or `/adaptive-dev <intent>` to [advance an idea](advance-an-idea.md). Neither changes the project default.

The Host resolves the choice once with `uv run devkit config task-approach` and keeps the task ID,
approach and origin together. Follow-ups keep that choice even if the default changes.
If the Host cannot identify the original task, it recovers the evidence before resuming.
For SDD it checks that `devkit-development` is installed and the `development` and `docs` assets are synchronized.
It then loads the common guidance with `uv run devkit get-context development` and reads
`.devkit/managed/development/context/sdd.md`.

## Choose a workflow

At a new SDD intake, the Host looks for a playbook that covers the requested operation and scope. If it finds one,
you can confirm or decline it. Unless the playbook says it is read-only, the Host waits for your answer before creating a branch or Unit or editing files.
The agent skips the search on follow-ups to the same task.

The examples use `context` for the verified continuation JSON. It contains `mode=continue`, the original `task_id`,
`state=active` and the task records in `evidence`. Pass it even when the project default is SDD.

The Host reads `uv run devkit spec policy --task-context "$context"`, identifies a defect against an agreed contract as `bugfix` and other work
as `feature`, then explains the planning depth, execution mode and effort.

| What needs deciding? | Route |
| --- | --- |
| Everything needed for a bounded change is settled. | `session` keeps the agreement in conversation without a Unit. |
| The direction is clear and the change needs a lasting design or contract record. | `spec` starts a spec bundle on `dev-<slug>`. |
| The direction is open. | `proposal` starts a draft for [Proposal Planning](plan-and-hand-off-a-proposal.md). |

Your request authorizes the agreed scope. The Host asks about unresolved choices before work that depends on them.
Approvals for acceptance, handoff and integration follow their own policies.

## Follow a spec

For a feature, the Host starts `dev-<slug>` and runs `uv run devkit spec new <slug> --task-context "$context"` there.
The bundle under `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` contains `spec.md`, `plan.md` and `tasks.md`.
For a defect, `uv run devkit spec new <slug> --task-kind bugfix --task-context "$context"` creates only `spec.md`.
Record a reproduction before closing the `reproduce` stage.
Use `uv run devkit workflow next --unit <dir>` to see the current stage and outstanding checks.

A project with `worktree=required` uses a separate task worktree for spec and proposal activities.
With `auto`, unrelated edits, concurrent work or your request trigger that isolation.
If a session uncovers a contract change, the agent keeps the existing work and raises the depth to `spec`
under the project's `depth_escalation` policy.

## Queue work for later

When you defer work, the Host saves the request and its rationale as a neutral request in the repository.
It has no delivery task or approach yet, so SDD and adaptive development share one backlog.
If you name a condition for reconsidering it, the request stays on hold until that condition is met.
Formal drafts for Proposal Planning wait in the same backlog. To list requests, drafts and specs without claiming any,
run `uv run devkit docs list proposal spec --all-namespaces -n 0`.

When nothing is underway, `/spec-next` checks prerequisites and recommends an eligible request or draft.
Active or paused adaptive work continues under its original task.

At pickup, the Host chooses the approach once from the current default or your explicit entry.
It publishes the transfer as one change before delivery starts. If someone else published a claim first, it reports the
owner and stops. Adaptive pickup [opens a workspace](advance-an-idea.md#pick-up-or-return-queued-work).
SDD pickup [turns the request into a formal draft](plan-and-hand-off-a-proposal.md#from-draft-to-review).

The Host proposes a split for mixed task kinds or goals
you can verify, ship and roll back separately. You decide whether to split.
For example, a parser fix and an independent search feature can become two drafts.
One migration with a single rollback boundary can stay together across several task waves.

## Sources

- [UC-route-development-intent](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/usecases/delivery/UC-route-development-intent.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-spec-bundles.md)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/worktree/CAP-WT-task-worktrees.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
