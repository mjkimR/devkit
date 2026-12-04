---
id: FB-docs-cli-list-in-containers-view-drift
title: The containers view lists only four devkit docs subcommands
scope: repo
kind: friction
category: docs-mismatch
target: ARCH-05-1-containers
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-04
---

# [FB-docs-cli-list-in-containers-view-drift] The containers view lists only four devkit docs subcommands

## 1. Friction / Question (friction, question)

- **Context**: `SPEC-rule-status-lookup` added `devkit docs show`; its reconcile review found that `ARCH-05-1-containers`
  section 2.4 lists the `devkit docs` CLI as `resolve`, `refs`, `list` and `search`.
- **Expectation**: The containers view names every mounted `devkit docs` subcommand, or points to the subcommand
  catalog of `CAP-HARN-command-mount`.
- **Actual**: `evidence`, `supersession` and now `show` are missing; the first two were already missing before this
  change.
- **Workaround (or Interpretation Chosen)**: Left the architecture document unchanged, since only
  `ARCH-05-2-components` is in the spec's write scope; the catalog in `CAP-HARN-command-mount` 4.2 now names the
  owner of `evidence` and `show`.
- **Suggestion**: List all `devkit docs` subcommands in section 2.4, or replace the list with a pointer to
  `CAP-HARN-command-mount` 4.2 so it cannot drift again.

## Evidence

```text
docs/architecture/ARCH-05-1-containers.md:121: **CLI**: `devkit docs` (`resolve`, `refs`, `list`, `search`)
packages/devkit-docs/src/devkit_docs/cli.py: resolve, refs, list, search, evidence, show, supersession
```

## Resolution

- **Disposition**: Session fix (7dcfd069e; ARCH-05-1-containers §2.4): the subcommand list is replaced by a pointer to the CAP-HARN-command-mount catalog; rules check passes.
