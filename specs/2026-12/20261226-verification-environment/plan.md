---
id: PLAN-verification-environment
spec: SPEC-verification-environment
---

# Technical Plan for `SPEC-verification-environment`

## 1. Constitution & Invariant Review

No conflict. `ARCH-07-deployment` section 1.3 and `ADR-test-selection-and-ci` retain automatic full selection.
`CAP-HARN-isolated-execution` assigns external resource isolation to the caller. Neither the launch contract
nor the CLI output described by `ARCH-08-1-agent-output` changes.

## 2. Architecture Overview & Impact

- US-1 and AC-01. Put the feature probe in setup because Git options vary by installation.
  The CI/CD guide compares actual versions with `scripts/releases/recipe.json` only for tests reaching
  `scripts/releases/prepare.py`. Reading the recipe avoids copying pins into the guide.
- US-2 and AC-02. In CI/CD, pass `env` as the native command because the exec runtime sets temporary
  variables before starting the child. Give pytest a fresh subdirectory to isolate its cleanup.
- These guides own contributor steps. Neither the release recipe nor the execution and project discovery
  mechanisms change. There is no design, domain or operations contract to update because no stored data,
  project identity, result or recovery action changes. No new dependency or migration is needed.

## 6. Verification & Test Plan

At handoff, setup lists Git without the probe and CI/CD lacks both examples. Compare the guide diff against
that baseline. Run the Git probe and compare workspace Python and uv with the recipe. Exercise the isolated
command with the Host and verify the plain fixture path and assertion. Use the same native test in this worktree.
Run `just lint-check`, `just check`, `just test-affected --base 13dfe4cf1 --tier all`,
`uv run devkit sync --check` and `uv run devkit rules check --ci --base 13dfe4cf1`.
