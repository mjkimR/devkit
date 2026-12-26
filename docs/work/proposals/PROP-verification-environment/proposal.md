---
id: PROP-verification-environment
title: "Make local verification prerequisites and temporary directories explicit"
summary: "Help contributors reproduce release and isolated test runs with a capable Git, the pinned tools and temporary projects outside the repository."
status: draft
workflow: sdd-proposal
created_at: 2026-12-26
task_kind: feature
planning_effort: medium
dev_effort: medium
---

# [PROP-verification-environment] Make local verification prerequisites and temporary directories explicit

## Request

Document and exercise these checks in the setup and verification guidance.

- Run `git --no-lazy-fetch rev-parse HEAD` from a checkout with a commit using the Git on the test process's PATH. Explain the remedy when the option is unavailable.
- When the selected tests exercise release preparation, compare the running Python and uv versions with `scripts/releases/recipe.json`. Keep fixture environments independent. Avoid making the release pins a prerequisite for unrelated selections.
- For root-sensitive pytest fixtures under `devkit exec start`, show how to allocate a fresh temporary directory outside the repository and use it for the child process and pytest's `--basetemp`. Verify that a plain fixture directory stays outside the enclosing project.

Start with guidance and reproducible checks. Preserve automatic full-suite fallback and the existing release checks.

## Rationale

Missing Git support, mismatched release tools and a fixture that inherits a parent project can each produce misleading failures. A contributor needs to distinguish these causes without changing the user's normal environment or weakening the tests.

## Source feedback

- `FB-setup-git-no-lazy-fetch`
- `FB-test-affected-release-recipe-preflight`
- `FB-exec-nested-pytest-projects`
