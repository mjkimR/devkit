# Development Setup

Prerequisites and initial setup for contributing to devkit.

## 1. Prerequisites

- **OS**: macOS or Linux (POSIX).
- **Python**: 3.12+
- **Tooling**: `uv` (>= 0.4.0), `just` (>= 1.35.0), and `git`.
- **Frontend changes only**: Node (^22.22.2, ^24.15.0 or >= 26) and npm, for the `devkit-viewer` page under
  `extensions/devkit-viewer/frontend/`. Installing and testing the Python packages never needs Node.
- **Modelled rules only**: Java 11 or newer and the TLA+ checker, for authors who change a rule of an invariant
  document that has a model (section 3).

History readers use Git's `--no-lazy-fetch` option. From a checkout with at least one commit, check
the Git on the test process's `PATH`, including in any isolated environment.

```bash
git --no-lazy-fetch rev-parse HEAD
```

Expect the commit ID and exit status 0. If Git reports an unknown option, put a Git executable that
supports it first on that process's `PATH` and repeat the probe. For tests that prepare releases,
also [check the release recipe](ci-cd.md#release-preparation-tests).

## 2. Workspace Initialization

Run the initialization recipe to create the virtual environment and install workspace packages:

```bash
git clone https://github.com/mjkimR/devkit.git
cd devkit
just init
```

`just init` resolves all workspace members (`libs/*`, `packages/*`, `bundles/*`, `extensions/*`, `tools/*`), installs test and development dependencies, and links the local packages.

## 3. Common Verification Commands

```bash
just lint                  # Run ruff check --fix and ruff format
just lint-check            # Verify linting without modifying files (as in CI)
just check                 # Run Pyright static type checker
just test                  # Full suite: nightly/release CI, manual checks, or selector fallback
just test devkit gate      # Run one module's areas or paths only (just test <module> [area|path...])
just test-affected         # Run the tests the changes since main can affect (--list to only show them; --tier unit-integration|e2e|all, default unit-integration)
just test-e2e              # Run one module's e2e tests, or all (just test-e2e [module] [area|path...])
just test-dist             # Run the devkit-dist tests in a separate environment without devkit-agt
just test-cov              # Run pytest with coverage report
just rules-check           # Run devkit governance rules check on the working tree
just rules-fix             # Apply the governance rules' safe fixes
just rules-test RULE-<id>  # Run a bundle rule's tests (run `uv run devkit sync` first: it tests the deployed copy)
just smoke                 # Build packages and verify fresh consumer installation
```

The commit gate's `verify-commands` runs `uv run devkit sync --check` (`.devkit/config.toml`): a commit that edits a
bundle source must carry the receipt `devkit sync` writes for it. The gate sees the working tree, so stage the
receipt with the source.

After changing `extensions/devkit-viewer/frontend/` (see [viewer](reference/viewer.md)):

```bash
just viewer install        # npm ci
just viewer lint           # prettier --check
just viewer format         # prettier --write; applies what lint reports
just viewer check          # svelte-check, warnings fail
just viewer test           # vitest
just viewer build          # rebuild the committed page; commit it with the sources
```

After changing a modelled rule or its model, under `<INV ID>/model/` beside the invariant document:

```bash
just tlc-fetch                             # download and verify the pinned TLA+ checker; a no-op when it is present
uv run devkit docs model check <INV ID>    # run one model; commit the record.json it writes with the rule
just models-check                          # run every model, as in CI
```

`[tool.docs.models]` of `.devkit/config.toml` pins the checker's path, version and SHA-256. The path is shared by all
worktrees, and `just init` does not fetch it. `uv run devkit rules check` needs neither Java nor the checker: it
compares the committed record with the rules.
