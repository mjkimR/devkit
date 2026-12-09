---
id: FB-evidence-strict-needs-viewer-deps-in-worktree
title: docs evidence --strict fails in a fresh worktree until viewer frontend dependencies exist
scope: repo
kind: friction
category: tool-error
target: devkit docs evidence --strict
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-evidence-strict-needs-viewer-deps-in-worktree] docs evidence --strict fails in a fresh worktree until viewer frontend dependencies exist

## 1. Friction / Question (friction, question)

- **Context**: a Development worker ran the required `uv run --frozen devkit docs evidence --strict` in its
  `devkit worktree start` checkout.
- **Expectation**: the check reports evidence for the worktree's documents.
- **Actual**: exit `1` with only `EVIDENCE_SOURCE_UNAVAILABLE` for the viewer source: the worktree has no
  `packages/devkit-viewer/frontend/node_modules`, whose `[FIX]` is `just viewer install` (network).
- **Workaround (or Interpretation Chosen)**: a temporary symlink to the base checkout's `node_modules` made the run
  exit `0`; the symlink was removed after each run because a symlinked `node_modules` is not matched by the ignore
  rule and shows as untracked.
- **Suggestion**: have worktree setup provide the viewer dependencies (or link the base checkout's), or let the
  required check name the unavailable viewer source without failing when the change touches no viewer file.

## Diagnostic Details

- **Reproduction**: `devkit worktree start dev-<slug>` then `uv run --frozen devkit docs evidence --strict`.
- **Expected / Actual**: exit 0 / exit 1, `EVIDENCE_SOURCE_UNAVAILABLE` (exit 69 from the viewer source).
- **Versions**: branch `dev-docs-compress-sweep`.
- **Conditions**: fresh worktree without `npm` install and no network authorization.
- **Workarounds Attempted**: symlink to the base checkout's `node_modules` (worked).
- **Related Assets**: `CAP-DOCS-contract-evidence`, `CAP-VIEW-repository-viewer`.

## Evidence

```text
[WARN] (EVIDENCE_SOURCE_UNAVAILABLE) source viewer is unavailable on this host ...: exited 69:
       error: viewer frontend dependencies are not installed (no packages/devkit-viewer/frontend/node_modules)
```

## Disposition

Resolved by `SPEC-docs-sweep-follow-ups`. `scripts/viewer.sh` links a task worktree's missing frontend
`node_modules` to the primary checkout's when that checkout has it, `install` removes such a link before `npm ci`,
and the ignore rule matches the link. Verified by `devkit docs evidence --strict` in the spec's worktree without a
manual symlink (exit `0`, `uncollected=0`, clean `git status`) and by `test_viewer_script.py`.
