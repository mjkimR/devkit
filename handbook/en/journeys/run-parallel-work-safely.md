---
sources:
  CAP-COLL-work-scope-registry: 0c8ad9d651d84e1c14b5e890f5427f9450d5402c
  CAP-DLV-project-policy: e5492926f23dd543a038e9c30bccae3d6e666a9c
  CAP-WT-task-worktrees: 81b3708b63b131ece97b7a43189300a8d709ea34
  UC-run-parallel-work-safely: 2668db0fa7e786a98b799cf873c638ff67dbd6e5
title: Run parallel work safely
---

# Run parallel work safely

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Suppose two proposals both target the same parser. They can be planned together if each agent writes only its
own proposal. Schedule their handoffs and implementation in sequence so the second starts from the first result.

## Compare activities

1. With `devkit-development` installed, check each task’s policy using its own continuation JSON with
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

- [UC-run-parallel-work-safely](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/usecases/collaboration/UC-run-parallel-work-safely.md)
- [CAP-COLL-work-scope-registry](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/collaboration/CAP-COLL-work-scope-registry.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/capabilities/worktree/CAP-WT-task-worktrees.md)
