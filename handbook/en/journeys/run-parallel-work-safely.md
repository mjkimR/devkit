---
sources:
  CAP-COLL-work-scope-registry: 770a9a34e1df5991c3a8440ae65617044dfa52a3
  CAP-DLV-project-policy: 9c1376afd7ba1e0e48731c1b3dc36ab5699bc3e9
  CAP-WT-task-worktrees: 2246e03c5b6c0130bc0eb6323a2233b88adae35e
  UC-run-parallel-work-safely: 2668db0fa7e786a98b799cf873c638ff67dbd6e5
title: Run parallel work safely
---

# Run parallel work safely

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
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

- [UC-run-parallel-work-safely](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/collaboration/UC-run-parallel-work-safely.md)
- [CAP-COLL-work-scope-registry](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/collaboration/CAP-COLL-work-scope-registry.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-WT-task-worktrees](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/worktree/CAP-WT-task-worktrees.md)
