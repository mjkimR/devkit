---
id: FB-viewer-lint-has-no-format-recipe
title: just viewer lint fails on formatting with no recipe that applies the formatting
scope: repo
kind: friction
category: missing-capability
target: scripts/viewer.sh
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-viewer-lint-has-no-format-recipe] just viewer lint fails on formatting with no recipe that applies the formatting

## 1. Friction / Question (friction, question)

- **Context**: Editing viewer Svelte and test files during a Development turn, then running the named frontend check.
- **Expectation**: A formatting failure of `just viewer lint` has a matching `just viewer <action>` that writes the
  formatting, as the Python side has `just lint` beside `just lint-check`.
- **Actual**: `scripts/viewer.sh` exposes `lint` (prettier `--check`) but no format action, although the frontend
  `package.json` defines a `format` script; `just viewer format` is not an accepted action.
- **Workaround (or Interpretation Chosen)**: ran `npx prettier --write <files>` from the frontend directory.
- **Suggestion**: add a `format` action to `scripts/viewer.sh` (and the `viewer` recipe help) that runs
  `npm run format`, and name it in the lint failure output.

- **Disposition**: session dev-feedback-hygiene-fixes (`scripts/viewer.sh`, `justfile`, viewer and setup references): `just viewer format` runs the frontend `format` script and a failing `just viewer lint` names it; verified by the viewer frontend check.
