---
sources:
  CAP-COLL-work-scope-registry: 770a9a34e1df5991c3a8440ae65617044dfa52a3
  UC-run-parallel-work-safely: 2668db0fa7e786a98b799cf873c638ff67dbd6e5
title: Collaboration
---

# Collaboration

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use work scope observation to see which activities share documents or code. The Host collects evidence when it
needs to [schedule parallel work](../journeys/run-parallel-work-safely.md). Workers edit their own files as usual.

## What the Host can see

```sh
uv run devkit spec scope collect
uv run devkit spec scope collect --base main --fetch origin --format json
```

Each run compares three sources together.

- **Creation records.** In an eligible linked [task worktree](worktree.md), `devkit spec new` and
  `devkit spec proposal handoff` try to record the initial scope. A missing record leaves creation intact.
  These snapshots can lag behind live work.
- **Branches.** Local and remote-tracking `plan-*` and `dev-*` refs show committed changes. The second example
  refreshes the configured remote's tracking branches. Without `--fetch`, the Host sees the cached refs.
  To coordinate across machines, push the declarations and changes for review. Private edits stay on each machine.
- **Accessible worktrees.** The Host sees declarations and committed, staged, unstaged and untracked paths.
  A change during collection can leave gaps. The observations come from different instants.

## Read the result

Inspect each `[PAIR]` and its `[EVIDENCE]` paths. In JSON, `summary.current_overlapping` counts observation pairs
that overlap now. Check `coverage` and `comparisons_complete` before relying on a zero count.
Scope collection leaves records and owner tokens alone. The result grants no write permission.

## Maintain the registry

Linked worktrees share `devkit-spec-scope/` under the common Git directory by default. Separate clones have
separate registries. The optional `[tool.spec.scope]` table sets `shared_path`, `namespace` and the lock timeout.

Finishing a task normally clears its record. To withdraw an abandoned task, run `uv run devkit spec scope release`
from its worktree. If a record outlives its worktree, inspect `uv run devkit spec scope sweep` before adding
`--apply`. A record that changes during cleanup stays in place with `SPEC_SCOPE_STALE_REVISION`.

## Sources

- [CAP-COLL-work-scope-registry](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/collaboration/CAP-COLL-work-scope-registry.md)
- [UC-run-parallel-work-safely](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/collaboration/UC-run-parallel-work-safely.md)
