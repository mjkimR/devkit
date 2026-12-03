---
id: PADR-contract-marker-plugin
title: Contract marker plugin ships in devkit-docs through pytest11
summary: "For validating contract markers in every suite without a forbidden import edge, we ship the plugin in devkit-docs as a pytest11 entry point required by each workspace pytest configuration, covering root and package runs, accepting that consumers installing devkit-docs load it too."
proposal: PROP-contract-test-marker
status: draft
created_at: 2026-12-03
---

# [PADR-contract-marker-plugin] Contract marker plugin ships in devkit-docs through pytest11

## 1. Context & Problem Statement

A `contract` marker names the capability rule a test verifies, and an unknown rule ID must fail collection
(`PROP-contract-test-marker`, direction 2). Validating an ID needs the document index and the rule ID grammar, which
`devkit-docs` owns (`devkit_docs.features.documents.models.ids`, extended by `PROP-capability-rule-ids`).

At the Planning head no suite registers a custom marker or loads a project pytest plugin, and there is no root or
package `conftest.py` above the test trees. pytest selects one configuration file per run from the common ancestor
of its path arguments: `just test <module>` (`scripts/module.sh`) and a run inside a package directory use the
package's `pyproject.toml` when it has `[tool.pytest.ini_options]` (devkit-advisory, -cli, -core, -dist, -docs,
-mcp, -spec, -viewer and `packages/devkit`), and the root file otherwise (devkit-adaptive, -catalog, -starter,
`tools/devkit-dev`) and for the full run. A root `conftest.py` is therefore not loaded by package runs, and an
`addopts` entry exists once per configuration file.

Two import constraints bound the choice: `devkit_dist` never imports `devkit_agt`, including dynamic module paths
and entry-point targets, and its tests run in an environment without `devkit-agt` (`ARCH-05-2-components` 1.2,
`just test-dist`); `devkit_core` imports no application package. `devkit-docs` itself depends on `devkit-agt`.

## 2. Decision Drivers

- Every suite validates the marker at collection: the full root run, `just test <module>` and a run from a package
  directory.
- No new import edge from a lower package, and no `devkit_docs` module path named in `devkit-dist` configuration.
- The dist-only environment keeps passing when its tests carry `contract` markers.
- A missing plugin is loud, never a silent loss of validation.
- Least configuration to keep in step across ten configuration files.

## 3. Considered Options

| Option | Coverage | Import constraints | Cost |
| --- | --- | --- | --- |
| A. Plugin in `devkit-docs`, `pytest11` entry point, `required_plugins` in each workspace configuration (selected) | Every run of the workspace environment, whatever its configuration file | No source import; `devkit-dist` configuration names no module | One entry point, one ini line per file; consumers who install `devkit-docs` load the plugin |
| B. Plugin module in `devkit-docs` loaded by `-p` in each `addopts` | Every configuration but `devkit-dist`, whose `addopts` cannot name a `devkit_docs` module and whose dist-only environment lacks it | `devkit-dist` excluded, so its package runs never validate | One `-p` per file; no consumer effect |
| C. Root `conftest.py` | Full root run only; package runs never load it | None | Fails the package-directory driver |
| D. Plugin in `devkit-core` | Would need the document index | `devkit-core` would import an application package | Forbidden |
| E. Plugin in `tools/devkit-dev` | Every workspace run | `devkit-dev` would import `devkit_docs` against its bundle-only layout | Splits the marker from the `devkit-docs` evidence command consumers get |

## 4. Decision Outcome

Chosen option: A, because it is the only option that validates in every workspace run (coverage driver) while no
configuration of `devkit-dist` names a `devkit_docs` module (import driver). Pending Planning question q1: if the
user keeps the plugin out of consumer environments, option B replaces it and `devkit-dist` package runs validate
only through the full root run.

1. The plugin is the transport adapter `devkit_docs.adapters.pytest_plugin`, registered under pytest's `pytest11`
   entry-point group as `devkit-contract` in `devkit-docs`. → CAP-DOCS-contract-evidence (planned) rule "Plugin"
   (MUST).
2. The plugin registers the `contract` marker in `pytest_configure` and imports nothing beyond pytest at load; it
   loads the document index only when a collected item carries the marker, so a run without markers pays no index
   cost. → CAP-DOCS-contract-evidence (planned) rule "Inert without markers" (MUST).
3. The plugin calls a use case of the new `devkit_docs.features.evidence` feature to validate markers; the feature
   depends on `devkit_docs.features.documents` and `devkit_dist.features.project`. → `ARCH-05-2-components` 1.1.
4. The root and every package `[tool.pytest.ini_options]` except `devkit-dist` set
   `required_plugins = ["devkit-docs"]`, so a run whose environment lacks the plugin or disables autoload stops
   before collection.
5. Every `[tool.pytest.ini_options]`, `devkit-dist` included, adds `--strict-markers` to `addopts`, so a misspelled
   marker name fails instead of silently dropping evidence. The tree collects all 7519 items under
   `--strict-markers` at the Planning head.
6. `devkit-dist` declares the marker in its `markers` ini list and sets no `required_plugins`, so its dist-only
   run accepts `contract` markers without validating them; the workspace runs validate them.
7. The project for validation is the devkit project containing pytest's `rootpath`, found the way `devkit docs`
   commands find it from the working directory.

## 5. Consequences

- Good: one mechanism covers the root run, `just test <module>`, package-directory runs and `test-affected`; the
  packages without their own pytest configuration inherit the root file.
- Good: no source import edge; `devkit-dist` configuration stays free of `devkit_docs` module paths.
- Bad: any environment that installs `devkit-docs` (a consumer's dev dependencies included) loads the plugin. It
  only registers the `contract` marker until a test uses it; `-p no:devkit-contract` disables it.
- Bad: the dist-only run cannot validate `devkit-dist` markers; the workspace runs do.
- Risk: the `devkit-core`, `devkit-advisory` and `devkit-cli` test configurations require an application
  package's plugin. This is test-environment configuration, not an import; the workspace environment always
  installs `devkit-docs`.

## 6. Confirmation

- `pytester` tests of `devkit_docs.adapters.pytest_plugin` under `packages/devkit-docs/tests/`: an unresolved rule
  ID, a document ID without a rule fragment and a malformed marker each fail collection with no test run, serially
  and under `-n 2`; a valid ID collects; a run without markers loads no index.
- A test that reads every `[tool.pytest.ini_options]` in the workspace and asserts `--strict-markers` everywhere,
  `required_plugins` everywhere but `devkit-dist`, and the marker declaration in `devkit-dist`.
- `just test-dist` passes with a `contract` marker present in a `devkit-dist` test.
