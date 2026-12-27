# devkit-agt

## Overview

The devkit developer harness: repository rules, delivery workflows, commit gates, task worktrees, tracked generated
files, approval-bound integration, compact command output, isolated native commands and a map of shared code. It ships no console script;
its commands are `devkit.commands` plugins mounted under the `devkit` executable of
[`devkit-dist`](../devkit-dist/README.md) (`ARCH-05-3-command-plugins`), so installing it installs the whole CLI.

- Layer: Platform and delivery (`packages/`, `ARCH-05-1-containers`). Imports use the regular `devkit_agt` package.
- Boundary: requires only `libs/` and `packages/` units (`devkit-core`, `devkit-advisory`, `devkit-dist`, each at its
  exact inventory-selected version, `ARCH-07-deployment`); its `search` extra selects `devkit-dist[search]`, which
  brings the `models/` source.

## Provides

- Commands: `devkit rules`, `workflow`, `gate`, `worktree`, `generated`, `integration`, `run`, `exec` and `shared`.
- Built-in bundles: `harness` (auto-selected; opt-in preset `run` adds the `AGENTS.md` pointer to `devkit run`, `shared-code` the
  [shared code rules](../../docs/reference/development/reference/shared.md)) and
  opt-in `authoring` ([rules reference](../../docs/reference/development/reference/rules.md#built-in-authoring-bundle)).
- Public library facades in each feature's `__init__.py`, including the rule API that bundle rules import.

## Install and Quick Start

Declare `devkit-agt` or `devkit-dist`, never both; `devkit-agt` brings `devkit-dist`, `devkit-core`, `devkit-cli`
and `devkit-advisory` from the same commit.
See the [installation guide](../../guides/INSTALL_GUIDE.md) for release wheels and tool
installations. For older Git sources, check the [0.2.0 path migration](../../guides/MIGRATION.md#020-path-migration).

```bash
uv add --dev "devkit-agt @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-agt"
uv run devkit sync            # deploys every installed auto_select bundle (devkit, advisory, harness)
uv run devkit rules check     # first repository rule run
```

## Structure and Verification

- `src/devkit_agt/features/`: `rules`, `workflow`, `gate`, `worktree`, `integration`, `generated`, `compact`,
  `shared` and `isolated_execution` (behind `devkit exec`); feature edges are declared in `.devkit/architecture.toml`.
- Workflow definition parsing and layout calculations stay in models; the definition and layout repositories own
  definition file loading and existing unit discovery.
- `src/devkit_agt/bundles/{harness,authoring}/` are data-only resource packages that load without importing feature
  implementations.
- Tests: `tests/unit/` and `tests/integration/` follow `features/<feature>/`; bundle tests live in
  `integration/bundles/`, package metadata and tooling checks in `integration/package/`, helpers in
  `tests/support/testsupport/`, and each rule's shipped tests beside the rule. Installed-wheel CLI scenarios run in
  the repository smoke suite.
- Run `just test agt`.

## Documentation

- Capabilities: `CAP-GOV-rules-engine`, `CAP-GOV-rule-authoring`, `CAP-DLV-workflow-orchestration`,
  `CAP-GATE-commit-gates`, `CAP-WT-task-worktrees`, `CAP-GEN-tracked-artifacts`, `CAP-CMP-bounded-execution`,
  `CAP-HARN-isolated-execution`, `CAP-HARN-command-mount`; development approach policy: `CAP-DLV-project-policy`.
- Architecture: `ARCH-05-2-components` (layers and use cases), `ARCH-05-3-command-plugins`,
  `ARCH-01-introduction-and-goals` (shared CLI conventions).
- Reference: [rules](../../docs/reference/development/reference/rules.md),
  [rules library](../../docs/reference/development/reference/rules-library.md),
  [workflow](../../docs/reference/development/reference/workflow.md), [gate](../../docs/reference/development/reference/gate.md),
  [worktree](../../docs/reference/development/reference/worktree.md),
  [integration](../../docs/reference/development/reference/integration.md),
  [generated](../../docs/reference/development/reference/generated.md),
  [compact](../../docs/reference/development/reference/compact.md), [exec](../../docs/reference/development/reference/exec.md),
  [distribution](../../docs/reference/development/reference/distribution.md) (harness bundle).
