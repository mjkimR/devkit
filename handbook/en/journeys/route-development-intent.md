---
sources:
  CAP-DIST-sync-and-transactions: 35839dbb52be9ee0c4bf288b46c7669f2cfbd5cd
  CAP-DLV-backlog-and-milestones: b018d37c63963777403607c3036018b50bd87876
  CAP-DLV-delivery-workflows: add4b30e63c2da9de4df0668b2708e8b7dd952ca
  CAP-DLV-project-policy: e0b778c37877dfb38c658fcb38676995fb698db2
  CAP-DLV-spec-bundles: 4c1c025599e83c98c13b67c5260b6fbdf3298df6
  CAP-HARN-agent-guidance: 8d921bfabf5bbce0c87e5cc36ea1204d47b43c3b
  CAP-WT-task-worktrees: 5a9c5159d231ce6feadbb6e1ce00c7687a1e1367
  UC-route-development-intent: b7603897312ba3f9ccbe90686a361d35f862e8e2
title: Route a development request
---

# Route a development request

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `51ea5f162788`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Describe the outcome to use the project default. Check it with `uv run devkit config show`.
The default development approach is `sdd`. To choose for one new task, use `/spec <intent>` for SDD
or `/adaptive-dev <intent>` to [advance an idea](advance-an-idea.md). Neither changes the project default.

The Host resolves the choice once with `uv run devkit config task-approach` and keeps the task ID,
approach and origin together. Follow-ups keep that choice even if the default changes.
If the Host cannot identify the original task, it recovers the evidence before resuming.
For SDD it checks that `devkit-spec` is installed and the `spec` and `docs` assets are synchronized.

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

Deferred work waits in the repository as draft proposals. When nothing is underway, `/spec-next` checks
prerequisites and recommends an eligible draft. The Host proposes a split for mixed task kinds or goals
you can verify, ship and roll back separately. You decide whether to split.
For example, a parser fix and an independent search feature can become two drafts.
One migration with a single rollback boundary can stay together across several task waves.

## Sources

- [UC-route-development-intent](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/usecases/delivery/UC-route-development-intent.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-spec-bundles.md)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/worktree/CAP-WT-task-worktrees.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
