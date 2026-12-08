---
id: FB-leaf-uv-run-relocks-reserved-lockfile
title: A leaf's permitted uv run check relocks the orchestrator-reserved uv.lock
scope: repo
kind: friction
category: instruction-conflict
target: spec-delegate references/payload.md (implementer brief) and the implementer role
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-08
---

# [FB-leaf-uv-run-relocks-reserved-lockfile] A leaf's permitted uv run check relocks the orchestrator-reserved uv.lock

## 1. Friction / Question (friction, question)

- **Context**: A wave leaf edited a package `pyproject.toml` dependency list; `uv.lock` was reserved for the
  orchestrator and the leaf was permitted `uv run pytest` as a read-only check.
- **Expectation**: Permitted checks write nothing outside the leaf's literal paths.
- **Actual**: The first `uv run` saw the changed `pyproject.toml`, relocked `uv.lock` and reinstalled a package in the
  shared venv, writing a reserved output during concurrent dispatch.
- **Workaround (or Interpretation Chosen)**: The orchestrator kept the lock after `uv lock --check` passed and recorded
  the deviation in the wave handoff.
- **Suggestion**: The implementer brief guidance should tell a leaf that edits dependency metadata to run Python
  checks with `uv run --frozen` (or name the lockfile as a known indirect output of `uv run`).

## Diagnostic Details

- **Reproduction**: Edit a workspace member's dependencies, then run `uv run pytest <path>` without `--frozen`.
- **Expected / Actual**: Expected no write; actual `uv.lock` rewritten (only the edited package entry).
- **Versions**: unknown uv version; devkit at the unit's base.
- **Conditions**: Concurrent wave leaves in one checkout.
- **Workarounds Attempted**: Verified with `uv lock --check`; succeeded.
- **Related Assets**: spec-orchestrate "Waves within one activity" step 2 (indirect outputs), implementer role.

## Evidence

```text
Leaf report: "the first permitted uv run pytest saw the changed pyproject.toml and relocked automatically".
git status after the wave: M uv.lock (devkit-viewer entry only); uv lock --check exit 0.
```

## Disposition

Resolved by `SPEC-wave-verification-tiers`. The `implementer` brief (`spec-delegate` `references/payload.md`) and the
`implementer` role require Python checks to run with `uv run --frozen`. Verified by
`packages/devkit-spec/tests/integration/bundles/spec/test_role_contracts.py`, the unit's review and `just
test-affected`.
