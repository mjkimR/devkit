---
id: FB-docs-consumer-e2e-tomlkit-private-insert
title: The document-only consumer E2E fails because config_template calls a private tomlkit method
scope: repo
kind: friction
category: tool-error
target: packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config_template.py
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-03
---

# [FB-docs-consumer-e2e-tomlkit-private-insert] The document-only consumer E2E fails because config_template calls a private tomlkit method

## 1. Friction / Question (friction, question)

- **Context**: Running the devkit-docs suite in a Development worktree (`uv run pytest packages/devkit-docs -n auto`).
- **Expectation**: `tests/e2e/bundles/docs/test_installed_consumer.py::test_document_only_built_wheels` passes on a
  change that does not touch devkit-dist.
- **Actual**: `devkit add docs:docs-skeleton` in the freshly built consumer venv exits `2` with
  `UNEXPECTED_ERROR AttributeError: 'TOMLDocument' object has no attribute '_insert_after'`. `config_template.py`
  calls `inner._insert_after(...)` (its comment says tomlkit has no public positional insert), and the dependency is
  pinned only as `tomlkit>=0.13`, so a newer tomlkit resolved in the built venv may lack the private method.
- **Workaround (or Interpretation Chosen)**: Treated as unrelated to the change and reported; `just test-affected`
  (unit and integration tiers) passed.
- **Suggestion**: Replace the private call with public tomlkit API, or cap tomlkit to the versions that keep it, and
  run the E2E against the resolved version.

## Diagnostic Details

- **Reproduction**: `uv run pytest packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py`.
- **Expected / Actual**: exit 0 / `AttributeError` from `config_template.py:88`.
- **Versions**: workspace venv tomlkit 0.15.1; the built consumer venv's tomlkit version is unknown.
- **Conditions**: local macOS worktree; the test builds wheels and installs them into a new venv.
- **Workarounds Attempted**: not attempted (devkit-dist is outside this unit's write scope).
- **Related Assets**: `packages/devkit-dist/pyproject.toml` (`tomlkit>=0.13`).

## Evidence

```text
[ERROR]  (UNEXPECTED_ERROR) AttributeError: 'TOMLDocument' object has no attribute '_insert_after'
packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config_template.py:88:
    inner._insert_after(keys[-1], name, value)  # tomlkit has no public positional insert
```
