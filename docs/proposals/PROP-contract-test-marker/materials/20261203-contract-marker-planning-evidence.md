---
id: MAT-contract-marker-planning-evidence
title: Contract marker Planning evidence
created_at: 2026-12-03
---

# [MAT-contract-marker-planning-evidence] Contract marker Planning evidence

Measured in the `plan-contract-test-marker` worktree at its Planning head (base 0659344f5), pytest 9.1.1, Python 3.12.8,
macOS on the Planning machine.

## Collection cost

| Command (repository root) | Result |
| --- | --- |
| `uv run --no-active pytest --collect-only -q -p no:cacheprovider` (first run) | 7519 tests collected in 8.35 s (9.8 s wall with `uv run`) |
| Same with `--strict-markers` (second run) | 7519 tests collected in 1.90 s |

`--strict-markers` collects every item today: the tree uses only the built-in `parametrize`, `skipif` and
`usefixtures` marks (768, 10 and 4 decorator uses), plus one module `pytestmark` with `skipif`.

## Configuration file per run

pytest picks the configuration file from the common ancestor of its path arguments, skipping a `pyproject.toml`
without `[tool.pytest.ini_options]`.

| Run | rootdir / configfile |
| --- | --- |
| `pytest` in `packages/devkit-core` | `packages/devkit-core/pyproject.toml` |
| `pytest packages/devkit-adaptive/tests` from the root | root `pyproject.toml` |
| `just test <module>` (`scripts/module.sh`, paths `<pkg>/tests` and `<pkg>/src`) | the package file when it has a pytest section, else the root file |
| `just test-dist` (`scripts/dist_only.sh`) | `-c packages/devkit-dist/pyproject.toml` in an environment without `devkit-agt` or `devkit-docs` |

Packages with their own pytest section: devkit-advisory, devkit-cli, devkit-core, devkit-dist, devkit-docs,
devkit-mcp, devkit-spec, devkit-viewer, `packages/devkit`. Without one (root file applies): devkit-adaptive,
devkit-catalog, devkit-starter, `tools/devkit-dev`. Every section sets `addopts = ["--import-mode=importlib"]`; none
declares `markers`, `required_plugins` or `--strict-markers`. No `conftest.py` exists above the per-package test trees,
and no package declares a `pytest11` entry point.

## Package dependencies relevant to the plugin home

`devkit-docs` depends on `devkit-core` and `devkit-agt` (which depends on `devkit-dist`); `devkit-dist` depends on
`devkit-core`, `devkit-cli` and `devkit-advisory`; `devkit-core` on `devkit-advisory`. `ARCH-05-2-components` 1.2:
`devkit_dist` never imports `devkit_agt`, `devkit_mcp` or the MCP SDK, including dynamic module paths and entry-point
targets. Consumers install `devkit-docs` as a dev dependency (`guides/INSTALL_GUIDE.md`), so a `pytest11` entry
point in it loads in their test environment.
