---
id: FB-repo-wide-ruff-fails-on-base
title: Repository-wide ruff check and format check fail on the base outside any change
scope: repo
kind: friction
category: other
target: uv run ruff check; uv run ruff format --check
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-repo-wide-ruff-fails-on-base] Repository-wide ruff check and format check fail on the base outside any change

## 1. Friction / Question (friction, question)

Nature: verification command noise.

- **Context**: Running the lint checks a Development payload names (`uv run ruff check`, `uv run ruff format --check`)
  from the repository root before the final change report.
- **Expectation**: Both pass on a clean base, so a failure points at the change.
- **Actual**: `ruff check` reports 19 errors and `ruff format --check` 57 files, all outside the change: Python
  scripts under `docs/materials/` and a spec bundle's `evidence/`, and Python code blocks in Markdown documents.
- **Workaround (or Interpretation Chosen)**: Compared the failing paths with the changed files and reported the rest
  as pre-existing.
- **Suggestion**: Exclude `docs/materials/`, spec evidence scripts and Markdown from the root ruff configuration, or
  name the package-scoped lint command in the payload and `docs/development/setup.md`.

## Evidence

```text
ruff check: 13 errors in docs/materials/2026-12/20261204-handoff-conflict-resolution/classify_replay.py,
6 in specs/2026-11/20261106-async-e2e-verification/evidence/measure_blocking.py.
ruff format --check: 57 files would be reformatted, none of them changed by this unit.
```

## Disposition

- **Disposition**: dev-repo-hygiene-fixes (`pyproject.toml`): the root `[tool.ruff]` exclude adds `docs` and `specs`,
  so bare `uv run ruff check .` and `uv run ruff format --check .` pass on the branch; verified by running both
  ("All checks passed!", "1559 files already formatted").
