---
id: PADR-contract-marker-plugin
title: Contract marker plugin ships in devkit-docs through pytest11
summary: "For validating contract markers in every suite without a forbidden import edge, we ship the plugin in devkit-docs as a pytest11 entry point that acts only where required_plugins names devkit-docs, leaving consumers untouched, accepting that devkit-dist package runs do not validate."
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
- No effect on consumer test runs that install `devkit-docs`, where `contract` may already be a marker of their own.
- Least configuration to keep in step across ten configuration files.

## 3. Considered Options

| Option | Coverage | Import constraints | Cost |
| --- | --- | --- | --- |
| A. Plugin in `devkit-docs`, `pytest11` entry point, active in every environment that installs it | Every workspace run, `devkit-dist` package runs included | No source import; `devkit-dist` configuration names no module | Consumers load it; a consumer test already using its own `contract` marker fails collection |
| A'. As A, but the plugin acts only when the run's `required_plugins` names `devkit-docs` (selected) | Every workspace run except `devkit-dist` package runs, which the full root run covers | As A | One ini line per file; no consumer effect |
| B. Plugin module in `devkit-docs` loaded by `-p` in each `addopts` | Same as A', since `devkit-dist` `addopts` cannot name a `devkit_docs` module | As A | One `-p` per file; no loud check for a missing plugin, so A' dominates it |
| C. Root `conftest.py` | Full root run only; package runs never load it | None | Fails the package-directory driver |
| D. Plugin in `devkit-core` | Would need the document index | `devkit-core` would import an application package | Forbidden |
| E. Plugin in `tools/devkit-dev` | Every workspace run | `devkit-dev` would import `devkit_docs` against its bundle-only layout | Splits the marker from the `devkit-docs` evidence command consumers get |

## 4. Decision Outcome

Chosen option: A', because it validates in every workspace configuration that can load `devkit-docs` (coverage
driver), names no `devkit_docs` module in `devkit-dist` configuration (import driver) and leaves consumer runs
untouched (consumer driver). Pending Planning question q1: if the user wants consumers to get validation too, option
A replaces it (clause 2 drops the activation condition and `devkit-dist` package runs validate as well).

1. The plugin is the transport adapter `devkit_docs.adapters.pytest_plugin`, registered under pytest's `pytest11`
   entry-point group as `devkit-contract` in `devkit-docs`. → CAP-DOCS-contract-evidence (planned) rule "Plugin"
   (MUST).
2. The plugin acts only when the run's `required_plugins` ini value names `devkit-docs`; otherwise it registers
   nothing and validates nothing. → CAP-DOCS-contract-evidence (planned) rule "Activation" (MUST).
3. When active, it registers the `contract` marker in `pytest_configure`, imports nothing beyond pytest at load and
   loads the document index only when a collected item carries the marker. → CAP-DOCS-contract-evidence (planned)
   rule "Activation" (MUST).
4. An invalid or unresolved marker is reported as a collection error of the item's module carrying the code, the
   node ID and the argument; the run exits non-zero and the module's tests do not run. Serially no test runs; under
   `pytest-xdist` other modules may still run, since stopping the whole distributed run would depend on xdist
   internals. → CAP-DOCS-contract-evidence (planned) rule "Validation at collection" (MUST).
5. The plugin calls a use case of the new `devkit_docs.features.evidence` feature to validate markers; the feature
   depends on `devkit_docs.features.documents` and `devkit_dist.features.project`. → `ARCH-05-2-components` 1.1.
6. The root and every package `[tool.pytest.ini_options]` except `devkit-dist` set
   `required_plugins = ["devkit-docs"]`, which both activates the plugin and stops a run whose environment lacks it
   (or disables autoload) before collection.
7. Every `[tool.pytest.ini_options]`, `devkit-dist` included, adds `--strict-markers` to `addopts`, so a misspelled
   marker name fails instead of silently dropping evidence. The tree collects all 7519 items under
   `--strict-markers` at the Planning head.
8. `devkit-dist` declares the marker in its `markers` ini list and sets no `required_plugins`, so its dist-only and
   package runs accept `contract` markers unvalidated; the full root run validates them.
9. The project for validation is the devkit project containing pytest's `rootpath`, found the way `devkit docs`
   commands find it from the working directory.

## 5. Consequences

- Good: one mechanism covers the root run, `just test <module>`, package-directory runs and `test-affected`; the
  packages without their own pytest configuration inherit the root file.
- Good: no source import edge; `devkit-dist` configuration stays free of `devkit_docs` module paths.
- Good: a consumer's own `contract` marker keeps working; consumers can opt in by naming `devkit-docs` in their
  `required_plugins`.
- Bad: `just test devkit-dist`, package-directory runs of `devkit-dist` and `just test-dist` do not validate its
  markers; the full root run in CI does.
- Bad: a stale marker left by a rule rename in a docs-only change passes `just test-affected` (its selection does not
  re-collect marked tests) and fails the full CI run, which the user trusts as the gate.
- Risk: a virtual environment not re-synced after this lands lacks the entry point, and `required_plugins` stops
  every `just test` run (`scripts/module.sh` runs `uv run --no-sync`) until `uv sync` or `just init`; pytest's
  "Missing required plugins" message names the plugin.
- Risk: the `devkit-core`, `devkit-advisory` and `devkit-cli` test configurations require an application
  package's plugin. This is test-environment configuration, not an import; the workspace environment always
  installs `devkit-docs`.

## 6. Confirmation

- `pytester` tests of `devkit_docs.adapters.pytest_plugin` under `packages/devkit-docs/tests/`: an unresolved rule
  ID, a document ID without a rule fragment and a malformed marker each fail collection with the code, node ID and
  argument, serially (no test runs) and under `-n 2` (non-zero exit, the module does not run); a valid ID collects;
  a run without markers loads no index; without `devkit-docs` in `required_plugins` the plugin registers nothing.
- A test that reads every `[tool.pytest.ini_options]` in the workspace and asserts `--strict-markers` everywhere,
  `required_plugins` everywhere but `devkit-dist`, and the marker declaration in `devkit-dist`.
- A `pytester` test runs a marked fixture under `-c` with the `devkit-dist` ini and `-p no:devkit-contract` and
  collects it without warning or error.
