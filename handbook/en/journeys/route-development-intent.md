---
sources:
  CAP-DIST-sync-and-transactions: 0f26deb3c972f9bddc14010a57802de609cabecd
  CAP-DLV-backlog-and-milestones: 9dd2e32e6ad9daf1dedabc814436cfdfa9b6001e
  CAP-DLV-delivery-workflows: 763e2f85ee52e8d5183811d72c72b795b4a08122
  CAP-DLV-project-policy: 033ce0656085cdb1553fe12e58a342150a8936e3
  CAP-DLV-spec-bundles: 9be490362fa5fbd97ba1519a8fa42cc0b01b4c1f
  CAP-HARN-agent-guidance: a691bcf13b2ce7cfaa4c12d6632ecc28cd566ce5
  CAP-WT-task-worktrees: 5a9c5159d231ce6feadbb6e1ce00c7687a1e1367
  UC-route-development-intent: 660fe25aca2037442e0d29bcb5608de91d410bc2
title: Route a development request
---

# Route a development request

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.0` at source commit `a1fea1ae8816`, generated 2026-12-12. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Describe the outcome you want or use `/spec <intent>`. With `devkit-spec` installed and the `spec` bundle
synchronized, the Host first checks `uv run devkit config show`. The shared development approach defaults to
`sdd`. Under `adaptive-dev`, follow [Advance an idea](advance-an-idea.md). Existing SDD records keep their checks.

## Choose a workflow

At a new SDD intake, the Host looks for a playbook that covers the requested operation and scope. If it finds one,
you can confirm or decline it. Unless the playbook says it is read-only, the Host waits for your answer before creating a branch or Unit or editing files.
The agent skips the search on follow-ups to the same task.

The Host reads `uv run devkit spec policy`, identifies a defect against an agreed contract as `bugfix` and other work
as `feature`, then explains the planning depth, execution mode and effort.

| What needs deciding? | Route |
| --- | --- |
| Everything needed for a bounded change is settled. | `session` keeps the agreement in conversation without a Unit. |
| The direction is clear and the change needs a lasting design or contract record. | `spec` starts a spec bundle on `dev-<slug>`. |
| The direction is open. | `proposal` starts a draft for [Proposal Planning](plan-and-hand-off-a-proposal.md). |

Your request authorizes the agreed scope. The Host asks about unresolved choices before work that depends on them.
Approvals for acceptance, handoff and integration follow their own policies.

## Follow a spec

For a feature, the Host starts `dev-<slug>` and runs `uv run devkit spec new <slug>` there.
The bundle under `specs/<YYYY-MM>/<YYYYMMDD>-<slug>/` contains `spec.md`, `plan.md` and `tasks.md`.
For a defect, `uv run devkit spec new <slug> --task-kind bugfix` creates only `spec.md`.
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

- [UC-route-development-intent](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/usecases/delivery/UC-route-development-intent.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-spec-bundles](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-spec-bundles.md)
- [CAP-DLV-backlog-and-milestones](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md)
- [CAP-HARN-agent-guidance](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/harness/CAP-HARN-agent-guidance.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/worktree/CAP-WT-task-worktrees.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.2.0/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
