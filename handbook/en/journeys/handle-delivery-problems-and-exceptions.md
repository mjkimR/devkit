---
sources:
  CAP-DLV-delivery-workflows: 24df8421f884de1af1a703ff3cefd0bb1228eff1
  CAP-DLV-workflow-envelopes: 4845dc511b192cae5386746433a5e724475f8075
  CAP-WT-task-worktrees: 2246e03c5b6c0130bc0eb6323a2233b88adae35e
  UC-handle-delivery-problems-and-exceptions: 9a228ac7b2d74db52f1589d39fd88d2875bd010c
title: Handle delivery problems and exceptions
---

# Handle delivery problems and exceptions

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

When several choices meet the agreed goal, scope and contract, the agent records its choice and continues.
An optional improvement can wait as feedback. If work would have to cross the agreement, stop before integration.
For a session, report the problem in conversation. For a Unit, preserve the evidence below.

A bugfix can trace a state that should never exist to code outside the task's boundary. For a Unit, the agent
records a scope extension if an adjacent, permitted file is enough and the characterized scope and contract hold.
If that scope changes, the Unit returns to `characterize`. Otherwise the agent records a problem.

If an SDD command returns `TASK_APPROACH_UNRESOLVED`, recover the original task ID and evidence before retrying.
For `SPEC_LIFECYCLE_INACTIVE`, check whether the task uses `adaptive-dev` or the command omitted the SDD
continuation under an adaptive default. Keep adaptive work in its own process without creating a Unit.

## Record the problem

The executor records the cause, attempts and recommended recovery in the run's worker envelope.
Use the actual stage and effort for this run.

```sh
uv run devkit workflow envelope worker --unit <dir> --stage <stage> --effort <effort> \
  --problem "<cause>" --tried "<attempt>" --recovery "<recommended recovery>"
```

Commit the unfinished work with that envelope. If the record or commit fails, preserve the checkout.
Report the last commit, dirty paths, attempted commands and missing records so the Host can recover.

## Check the hold

Run `uv run devkit workflow envelope check --unit <dir>` in the source checkout.
`[BLOCKED]` identifies a problem or malformed worker record. `[PENDING_QUESTION]` calls for an answer.
An unresolved problem holds gates from its stage onward and prevents handoff. The Host checks these holds
before approving a merge. The integration command itself reads no envelopes.

## Resolve and resume

The person or agent who fixes the cause within scope records the resolution and commits it with the fix.
Use the actual file that reported the problem.

```sh
uv run devkit workflow envelope resolution --unit <dir> --resolves worker-01.yaml --summary "<what fixed it>"
uv run devkit workflow envelope check --unit <dir>
```

If the remedy fails, keep the problem open. If the check clears, resume at the current stage.
A retry limit, tool failure or unresolved conflict that needs your intervention enters `exception`.
After you handle the cause, the workflow returns to the stage that raised it.

If the agreement must change, decide whether to start a new draft, supersede or abandon the task.
Preserve the feedback and record the close on the base before [discarding the branch](resolve-stale-activity-branches.md).
If a final check fails **after landing**, keep the completed Git effects, repair the target in scope and recheck.

## Sources

- [UC-handle-delivery-problems-and-exceptions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-envelopes.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md)
