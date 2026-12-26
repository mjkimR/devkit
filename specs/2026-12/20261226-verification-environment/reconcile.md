---
reconcile_id: REC-verification-environment
status: resolved
targets:
  - file: docs/reference/development/setup.md
    resolution: modified
  - file: docs/reference/development/ci-cd.md
    resolution: modified
formal_docs:
  design: "none: prepare.recipe and the isolated execution runtime still use their existing inputs."
  domain: "none: project root discovery and the meaning of a plain directory are unchanged."
  operations: "none: the guides use existing commands and introduce no new failure, recovery action or permission."
---

# Reconciliation for `SPEC-verification-environment`

## Contributor guidance

Setup owns the Git probe. Git 2.43.0 rejected the option with exit 129 and Git 2.56.1 returned the
commit ID with exit 0. The CI/CD guide reads the same Python and uv versions as
`scripts/releases/prepare.py` from `scripts/releases/recipe.json`. Both matched in this worktree.
The guide keeps `ARCH-07-deployment` section 1.3 selection and full fallback intact.

The isolated execution runtime sets temporary variables before calling the native command.
The CI/CD example uses `env` in that command, consistent with `CAP-HARN-isolated-execution`.
The Host verified a single pass and no enclosing project under `/var/tmp` in run
`06c827fd18db4510a67f8fa026724369`. The same native test passed here.
Only contributor instructions changed. There are no planned rules, new terms or code entrypoints to promote.

## Source feedback

`FB-setup-git-no-lazy-fetch`, `FB-test-affected-release-recipe-preflight` and
`FB-exec-nested-pytest-projects` remain promoted. No work was deferred.
