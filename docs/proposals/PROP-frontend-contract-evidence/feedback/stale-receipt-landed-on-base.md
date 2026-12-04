---
id: FB-stale-receipt-landed-on-base
title: A base commit editing bundle rule tests without a receipt refresh blocks every new worktree
scope: repo
kind: friction
category: tool-error
target: devkit sync --locked
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-04
---

# [FB-stale-receipt-landed-on-base] A base commit editing bundle rule tests without a receipt refresh blocks every new worktree

## 1. Friction / Question (friction, question)

- **Context**: Starting a Planning worker turn in a fresh `plan-<slug>` worktree created from the base.
- **Expectation**: The base carries a receipt that matches its bundle sources, so `devkit sync --locked` renders
  `.devkit/managed/` in a new worktree and the worker's devkit commands and commit gate work.
- **Actual**: A base commit had edited in-source bundle rule tests (`rules/<rule>/tests/test_rule.py` of two bundles)
  without the `devkit sync` receipt update. In the new worktree `devkit sync --locked` refused with
  `RECEIPT_STALE` (an INTERACTION code), `.devkit/managed/` stayed absent, and `get-context`, `workflow next`,
  `workflow envelope`, `rules check` and the pre-commit gate (`RULES_LOAD_FAILED`) all failed. The worker could not
  record a problem envelope either, and the turn returned `failed` until the Host refreshed the receipt on the base.
- **Workaround (or Interpretation Chosen)**: The Host ran `devkit sync` on the base and committed the receipt; the
  worktree was fast-forwarded.
- **Suggestion**: Make a commit that changes bundle sources without the matching receipt fail a gate where it is
  made (the commit gate or `just verify`/CI), so a stale receipt never reaches the base; the base checkout kept
  working only because its older render was still present.

## Evidence

```text
worktree: uv run devkit sync --locked -> [ERROR] (RECEIPT_STALE) ... it wrote nothing; [FIX] uv run devkit sync
base checkout: uv run devkit sync --dry-run -> update .devkit/installation.json and two managed rule tests
git commit (worktree) -> RULES_LOAD_FAILED synchronized rule .devkit/managed/.../rule.py is missing (x23)
```
