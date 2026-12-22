---
sources:
  CAP-COLL-work-scope-registry: f6d4c1fd39c34091567f12d60d17367e8630ebea
  CAP-DLV-project-policy: e0b778c37877dfb38c658fcb38676995fb698db2
  CAP-WT-task-worktrees: 5a9c5159d231ce6feadbb6e1ce00c7687a1e1367
  UC-run-parallel-work-safely: 0d974e0c636645b44666c8442980b3c83f3bdf72
title: Run parallel work safely
---

# Run parallel work safely

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `334f10096f62`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Suppose two proposals both target the same parser. They can be planned together if each agent writes only its
own proposal. Schedule their handoffs and implementation in sequence so the second starts from the first result.

## Compare activities

1. With `devkit-spec` installed, check each task’s policy using its own continuation JSON with
   `uv run devkit spec policy --task-context "$context"`. Give each selected activity its own
   [task worktree](../areas/worktree.md). A draft on the base becomes visible once it has a `plan-*` or `dev-*` source.
2. Run `uv run devkit spec scope collect` before dispatch and again when the work changes.
   Inspect the paths, source and `horizon` of each overlap.
3. For a `current` overlap, run the conflicting activities one at a time. An observed write during Planning
   counts as current. For a `future`-only overlap, the shared path still belongs to a Planning declaration or
   candidate on at least one side. Let disjoint Planning edits proceed, then treat the overlap as current before handoff.

## Check what is missing

`SPEC_SCOPE_COLLECTION_PARTIAL` keeps the useful results. Check unresolved paths, missing bases and unreadable
sources before deciding that tasks can proceed together. Uncompared pairs can still overlap.
If you see `SPEC_SCOPE_COLLECTION_FAILED`, resolve the reported access or size issue and collect again.

When the first task lands, check its cleanup and refresh the [scope evidence](../areas/collaboration.md)
before starting the next conflicting activity.

## Sources

- [UC-run-parallel-work-safely](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/usecases/collaboration/UC-run-parallel-work-safely.md)
- [CAP-COLL-work-scope-registry](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/worktree/CAP-WT-task-worktrees.md)
