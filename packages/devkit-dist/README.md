# devkit-dist

## Overview

Agent asset distribution with the sole `devkit` console script: bundles, native agent projections, transactional sync
and the installation receipt, context loading, playbooks and native host hooks. It owns the `.devkit/config.toml`
schema and the receipt format, and runs no repository rules, commit gates or delivery workflows; those come from
[`devkit-agt`](../devkit-agt/README.md), which mounts its commands under the same executable.

- Layer: Platform and delivery (`packages/`, `ARCH-05-1-containers`). Imports live under `devkit_dist`.
- Boundary: requires only `libs/` units (`devkit-core`, `devkit-cli`, `devkit-advisory`, each at its exact
  inventory-selected version); its `search` extra adds the embedding model from the `models/` source with `numpy` and
  `tokenizers` for dense and hybrid search. It never imports `devkit_agt` (`just test-dist` runs without it).

## Provides

- Commands: `devkit sync`, `add`, `remove`, `status`, `config`, `context`, `get-context`, `playbook`, `override`, `bundle` and
  `host hook` ([distribution reference](../../docs/reference/development/reference/distribution.md)); `devkit add --global`
  deploys global-eligible assets once per home directory (`CAP-DIST-global-scope`).
- Built-in bundles: `devkit` and `advisory` (auto-selected), opt-in
  [`context-reminder`](../../docs/reference/development/reference/host.md) for Codex compaction,
  and opt-in `git-commits`
  ([gate reference](../../docs/reference/development/reference/gate.md#built-in-git-commits-bundle)).
- In a distribution-only installation, harness command names answer `HARNESS_COMMAND_UNAVAILABLE` and deployed
  rule, gate or workflow assets warn `HARNESS_ENGINE_MISSING` (`ARCH-05-3-command-plugins`).

## Install and Quick Start

Declare `devkit-dist` alone only for distribution without the harness; a harness project declares `devkit-agt`
instead, never both. See the [installation guide](../../guides/INSTALL_GUIDE.md) for release wheels and tool
installations. For older Git sources, check the [0.2.0 path migration](../../guides/MIGRATION.md#020-path-migration).

```bash
uv add --dev "devkit-dist @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-dist"
uv run devkit sync            # deploys every installed bundle that declares auto_select
uv run devkit add <bundle>    # selects any other bundle
```

## Recover an assignment

`devkit get-context` loads bundle guidance. A Host can use `uv run devkit context refresh`
in its bound checkout to recover personal reminders without IDs. To capture progress at once,
include `changes` in `context bind`. The name defaults to the assignment key. Verify the live request and
original evidence before acting. See [working context commands](../../docs/reference/development/reference/working-context.md).

## Structure and Verification

- `src/devkit_dist/features/`: `project` (configuration, receipt, workspace queries, Host notes), `distribution` (bundles,
  sync, context, playbooks, overrides; CLI modules composed in `cli/app.py`), `host` (hooks, host adapters,
  `devkit status`) and `search`. Edges: distribution uses project, search and host; host uses project
  (`.devkit/architecture.toml`).
- `adapters/` binds the `devkit-cli` output contract to the `devkit` logger and `DEVKIT_` prefix; `cli.py` composes
  the lazy root group and plugin lookup; `bundles/{devkit,advisory,git_commits}/bundle/` are data-only.
- Project listing, status and override operations keep discovered package resources open until their results are
  collected.
- Tests: `tests/unit/` (contracts, algorithms, `architecture/test_layering.py` for wheel ownership and data-only
  bundles), `tests/integration/` (real filesystem/Git, command composition and lazy loading, installed plugins),
  helpers in `tests/support/distsupport/`; built-wheel CLI combinations run in the repository smoke suite.
- Run `just test dist`, and `just test-dist` for the check without the harness installed.

## Documentation

- Capabilities: `CAP-DIST-sync-and-transactions` (sync, `--recover`, deprecated configuration tables),
  `CAP-DIST-context-and-playbooks` (context prerequisites, `context.required`), `CAP-DIST-content-packages`,
  `CAP-DIST-agent-projections`, `CAP-DIST-manifest-spec`, `CAP-DIST-global-scope`, `CAP-SRCH-document-search`;
  development approach policy: `CAP-DLV-project-policy`.
- Architecture: `ARCH-05-4-distribution-components`, `ARCH-05-3-command-plugins`, `ARCH-07-deployment`.
- Reference: [distribution](../../docs/reference/development/reference/distribution.md),
  [host](../../docs/reference/development/reference/host.md), [search](../../docs/reference/development/reference/search.md).
