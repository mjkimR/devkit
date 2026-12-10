---
id: FB-arch-hook-row-omits-hygiene-providers
title: Ecosystem boundaries Extension Hooks row names devkit-spec as the only hook provider
scope: repo
kind: friction
category: docs-mismatch
target: ARCH-04-1-ecosystem-boundaries
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-arch-hook-row-omits-hygiene-providers] Ecosystem boundaries Extension Hooks row names devkit-spec as the only hook provider

## 1. Friction / Question (friction, question)

- **Context**: Assessing architecture impact of a new devkit-docs `devkit.hygiene` provider during Planning.
- **Expectation**: The Shared Data Contracts table of `ARCH-04-1-ecosystem-boundaries` lists the packages that provide
  the `attach_check`, `hygiene` and `post_finish` hooks.
- **Actual**: The row names only `devkit-spec` as provider, while devkit-agt already registers the `worktree-stale`
  hygiene provider; a devkit-docs provider would widen the gap.
- **Workaround (or Interpretation Chosen)**: The proposal states the drift as out of its scope in `target-docs.md`.
- **Suggestion**: Name the providers by package in that row, or state that providers may come from any package.

## Evidence

```text
docs/architecture/ARCH-04-1-ecosystem-boundaries.md:81: "| **Extension Hooks** (`attach_check`, `hygiene`, `post_finish`) | `devkit-agt` (contracts); `devkit-spec` (providers) | ..."
packages/devkit/pyproject.toml:53-54: devkit.hygiene entry point worktree-stale registered by the devkit-agt wheel.
```

- **Disposition**: dev-docs-guidance-hygiene (`docs/architecture/ARCH-04-1-ecosystem-boundaries.md`): the Extension Hooks row names each provider by package (devkit-agt `worktree-stale`; devkit-docs `docs-adr-traces`, `docs-remarks`; devkit-spec `attach_check`, `post_finish`, `spec-planned-rules`, `spec-rejected-proposals`) and its purpose text matches the providers; verified against each package's `pyproject.toml` entry points and by `devkit rules check`.
