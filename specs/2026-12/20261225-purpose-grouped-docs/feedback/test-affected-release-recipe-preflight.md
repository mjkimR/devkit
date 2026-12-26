---
id: FB-test-affected-release-recipe-preflight
title: A full affected run can reach release tests with incompatible local tools
scope: repo
kind: friction
category: tool-error
target: just test-affected --tier all
origin: agent
severity: workaround
recurring: false
status: promoted
created_at: 2026-12-25
---

# [FB-test-affected-release-recipe-preflight] A full affected run can reach release tests with incompatible local tools

## 1. Friction

- **Context**. A shared helper change selected the full test set, including release recipes.
- **Expectation**. The workspace environment would support the checks the selection required.
- **Actual**. A local patch version difference reached the release cases and produced many failures.
- **Workaround**. Use the recipe versions in this worktree and let fixture projects own their environments.
- **Suggestion**. Show the expected and actual tool versions when the selection includes release
  recipes. A single diagnostic would distinguish setup problems from feature regressions early.

## Diagnostic Details

- **Reproduction**. Run `just test-affected --tier all` with the local versions below on a change
  that selects the entire suite.
- **Expected / Actual**. The selector started the release tests, which failed with `RELEASE_INPUT_INVALID`.
- **Versions**. Local Python 3.12.3 and uv 0.12.9. Recipe Python 3.12.8 and uv 0.12.8.
- **Conditions**. Linux worktree, full selection, isolated pytest temporary directory.
- **Workarounds Attempted**. A common `UV_PROJECT_ENVIRONMENT` also affected fixture projects.
  Unsetting it and using the pinned versions in the worktree let the affected modules pass.
- **Related Assets**. `scripts/affected_tests.py`, `scripts/releases/recipe.json`, `just test-affected --tier all`.

## Evidence

```text
The initial run had 36 failures, including 27 in the release cycle and selective release suites.
After the version and path corrections the selected retry finished with 247 passes and one skip.
```

- **Disposition**: `PROP-verification-environment` — Explain how to match the release recipe only when the selection needs it.
