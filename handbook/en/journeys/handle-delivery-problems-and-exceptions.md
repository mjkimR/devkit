---
sources:
  CAP-DLV-delivery-workflows: add4b30e63c2da9de4df0668b2708e8b7dd952ca
  CAP-DLV-workflow-envelopes: 02b74f19afef4c57f968db5301b55d3fecbe6ea2
  CAP-WT-task-worktrees: 5a9c5159d231ce6feadbb6e1ce00c7687a1e1367
  UC-handle-delivery-problems-and-exceptions: e5ff24aeeb17d43e8b8ae6379f5ea0882eb570fe
title: Handle delivery problems and exceptions
---

# Handle delivery problems and exceptions

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `51ea5f162788`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

When several choices meet the agreed goal, scope and contract, the agent records its choice and continues.
An optional improvement can wait as feedback. If work would have to cross the agreement, stop before integration.
For a session, report the problem in conversation. For a Unit, preserve the evidence below.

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

- [UC-handle-delivery-problems-and-exceptions](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/usecases/delivery/UC-handle-delivery-problems-and-exceptions.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/worktree/CAP-WT-task-worktrees.md)
