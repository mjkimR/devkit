---
id: FB-consumer-probe-in-worktree-joins-uv-workspace
title: A consumer-project probe under the worktree's ignored probe path joins the repository's uv workspace
scope: repo
kind: suggestion
category: other
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-delegate/references/payload.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-consumer-probe-in-worktree-joins-uv-workspace] A consumer-project probe under the worktree's ignored probe path joins the repository's uv workspace

Nature: probe placement guidance; a delegated reproduction mutated tracked files from inside the ignored probe path.

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: payloads name an ignored probe path inside the assigned worktree (`/scratch/...`). A
  delegated reproduction of consumer-project behavior ran `uv init` and `uv add --editable` there.
- **Proposed Procedure**: state in the payload guidance that a probe creating its own Python project inside the
  worktree uses a plain venv (`uv venv` + `uv pip install`) or `uv init --no-workspace`, and sets
  `GIT_CEILING_DIRECTORIES` and its own `.devkit/` so neither Git nor devkit's root lookup resolves to the worktree.
- **Expected Benefit**: no silent edits to tracked `pyproject.toml` and `uv.lock` from an "ignored" path, and no
  probe command acting on the worktree's devkit installation.
- **Cost & Risk**: one sentence in the payload reference; no code change.
- **Attempted**: observed in this session; the role reverted the two tracked edits and switched to a plain venv,
  which worked.

## Evidence

```text
uv auto-registered the scratch project: "scratch/managed-rule-repro/consumer" added to <worktree>/pyproject.toml
[tool.uv.workspace] members and 28 lines for a `consumer` package added to <worktree>/uv.lock; reverted by hand,
then `git diff --stat pyproject.toml uv.lock` was empty. Before `.devkit/` existed in the probe, devkit's root
lookup walked up to the worktree's `.devkit` (a dry run failed with SELECTION_INVALID).
```

- **Disposition**: session dev-feedback-guidance-fixes (spec-delegate payload reference): a probe that creates its own Python project or devkit installation uses a plain venv, its own `.devkit/` and `GIT_CEILING_DIRECTORIES`; verified by `devkit sync` projection and the bundle guidance tests.
