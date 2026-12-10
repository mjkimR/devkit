---
id: ADR-contract-marker-plugin
title: Contract marker plugin ships in devkit-docs through pytest11
summary: "For validating contract markers in every suite without a forbidden import edge, we ship the plugin in devkit-docs as an always-on pytest11 entry point, consumers included, accepting that a consumer's own contract marker now fails collection unless it opts out with -p no:devkit-contract."
proposal: SPEC-contract-test-marker
status: accepted
created_at: 2026-12-03
---

# [ADR-contract-marker-plugin] Contract marker plugin ships in devkit-docs through pytest11

Superseded in part by `ADR-warning-contract-validation`: Decision Outcome clause 4 and the failure parts of clause 5, which now
hold only under strict validation or when the project's warning filters escalate the warning (Escalated warning), and clause 9, the consumer note. Its registration, activation, lazy loading, opt-out,
configuration and plugin-disabled clauses remain in force.

## 1. Context & Problem Statement

A `contract` marker names the capability rule a test verifies, and an unknown rule ID must fail collection
(`SPEC-contract-test-marker`, direction 2). Validating an ID needs the document index and the rule ID grammar, which
`devkit-docs` owns (`devkit_docs.features.documents.models.ids`, extended by `SPEC-capability-rule-ids`).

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

Consumer projects install `devkit-docs` as a dev dependency (directly, or through `devkit-spec` or
`devkit-adaptive`), so a `pytest11` entry point loads in their test runs too. The user decided that consumers get
validation as well: they migrate when they upgrade.

## 2. Decision Drivers

- Every suite validates the marker at collection: the full root run, `just test <module>` and a run from a package
  directory.
- Consumer projects that install `devkit-docs` validate their `contract` markers the same way (user decision).
- No new import edge from a lower package, and no `devkit_docs` module path named in `devkit-dist` configuration.
- The dist-only environment keeps passing when its tests carry `contract` markers.
- A missing plugin is loud where markers are used, never a silent loss of validation.
- A suite with no `contract` marker, in any project, is unaffected.
- Least configuration to keep in step across ten configuration files.

## 3. Considered Options

| Option | Coverage | Import constraints | Cost |
| --- | --- | --- | --- |
| A. Plugin in `devkit-docs`, `pytest11` entry point, active in every environment that installs it (selected) | Every workspace run, `devkit-dist` package runs included, and every consumer run | No source import; `devkit-dist` configuration names no module | A consumer test already using its own `contract` marker fails collection after upgrading until it opts out |
| A'. As A, but the plugin acts only when the run's `required_plugins` names `devkit-docs` | Every workspace run except `devkit-dist` package runs; consumers only by opting in | As A | One ini line per file; consumers get no validation by default, against the user decision |
| B. Plugin module in `devkit-docs` loaded by `-p` in each `addopts` | Same as A' | As A | One `-p` per file; no consumer coverage |
| C. Root `conftest.py` | Full root run only; package runs never load it | None | Fails the package-directory driver |
| D. Plugin in `devkit-core` | Would need the document index | `devkit-core` would import an application package | Forbidden |
| E. Plugin in `tools/devkit-dev` | Every workspace run | `devkit-dev` would import `devkit_docs` against its bundle-only layout | Splits the marker from the `devkit-docs` evidence command consumers get |

## 4. Decision Outcome

Chosen option: A, because it validates in every workspace run and every consumer run that installs `devkit-docs`
(coverage and consumer drivers), names no `devkit_docs` module in `devkit-dist` configuration (import driver) and
loads nothing for a suite without markers (unaffected-suite driver). It replaces the `required_plugins` gate of
option A' that an earlier Planning turn proposed.

1. The plugin is the transport adapter `devkit_docs.adapters.pytest_plugin`, registered under pytest's `pytest11`
   entry-point group as `devkit-contract` in `devkit-docs`. → `CAP-DOCS-contract-evidence#plugin` (MUST).
2. The plugin is active in every pytest run that loads it, with no ini condition; `-p no:devkit-contract` (or
   `PYTEST_DISABLE_PLUGIN_AUTOLOAD`) is the only way to turn it off. → `CAP-DOCS-contract-evidence#activation` (MUST).
3. It registers the `contract` marker and the `--contract-index` option in `pytest_configure`, imports nothing beyond
   pytest at load and loads the project and its document index only when a collected item carries the marker; a run
   without markers reads no project file. → `CAP-DOCS-contract-evidence#activation` (MUST).
4. An invalid or unresolved marker is reported as a collection error of the item's module carrying the code, the
   node ID and the argument; the run exits non-zero and the module's tests do not run. Serially no test runs; under
   `pytest-xdist` other modules may still run, since stopping the whole distributed run would depend on xdist
   internals. → `CAP-DOCS-contract-evidence#validation-at-collection` (MUST).
5. The project is the devkit project containing pytest's `rootpath`, found the way `devkit docs` commands find it
   from the working directory. An argument that does not resolve fails with the shared resolution's own code:
   `DOCS_ID_UNRESOLVED` or `DOCS_ID_DUPLICATE` for its document part, `DOCS_RULE_UNRESOLVED` or
   `DOCS_RULE_DUPLICATE` for its rule part. A project with no capability documents or no `.devkit/` resolves no
   document, so every marker there fails with `DOCS_ID_UNRESOLVED`; there is no separate code. A project lookup that
   raises (for example `DEVKIT_ROOT_NESTED`) is a collection error of the marked module carrying that code. Every
   collection error of the plugin names the opt-out `-p no:devkit-contract` as the fix when `contract` is the
   project's own marker.
   → `CAP-DOCS-contract-evidence#validation-at-collection` and `CAP-DOCS-contract-evidence#opt-out` (MUST).
6. The plugin calls a use case of the new `devkit_docs.features.evidence` feature to validate markers; the feature
   depends on `devkit_docs.features.documents` and `devkit_dist.features.project`. → `ARCH-05-2-components` 1.1.
7. No configuration sets `required_plugins`: activation no longer needs it, and `--strict-markers` already makes a
   missing plugin loud wherever markers are used, because only `devkit-dist` and `devkit-core` declare the marker in
   ini (`devkit-core` since `SPEC-adaptive-kernel-followups`, for the smoke foundation stage without `devkit-docs`).
   Every `[tool.pytest.ini_options]`, `devkit-dist` included, adds `--strict-markers` to `addopts`, so a misspelled
   marker name, or a `contract` marker in an environment without the plugin, fails collection instead of silently
   dropping evidence. The tree collects all 7519 items under `--strict-markers` at the Planning head.
8. `devkit-dist` declares the marker in its `markers` ini list, so `just test-dist` and any run in an environment
   without `devkit-docs` accept its markers unvalidated; in the workspace environment the plugin loads and its
   package runs validate them too. `devkit-core` declares it the same way for the smoke foundation stage, which runs
   its tests without `devkit-docs` (since `SPEC-adaptive-kernel-followups`).
9. The consumer migration is stated where consumers read upgrades: the upgrade bullets of `guides/INSTALL_GUIDE.md`
   and the `devkit-docs` README name the breaking behavior (a test carrying the project's own `contract` marker now
   fails collection) and the opt-out `-p no:devkit-contract` in the project's pytest `addopts`, with its own
   `markers` declaration, and tell an upgraded environment to sync. Both are standing statements with no version
   reference, since the version is chosen only in the release commit. This decision's summary names the same
   behavior and opt-out. The repository keeps no hand-written changelog, so no other release-notes file changes.
10. When the plugin is disabled in the project (`-p no:devkit-contract` or autoload off), `--contract-index` is not
    registered; `devkit docs evidence` recognizes that pytest usage error and reports `EVIDENCE_PLUGIN_DISABLED`
    (exit `2`), whose `[ACTION]` says the project turned the contract plugin off and so has no contract evidence. It
    never forces `-p devkit-contract`, which would re-enable validation of the project's own marker.
    → `CAP-DOCS-contract-evidence#evidence-report` (MUST).

## 5. Consequences

- Good: one mechanism covers the root run, `just test <module>`, package-directory runs of every package including
  `devkit-dist`, `test-affected` and consumer runs; the packages without their own pytest configuration inherit the
  root file.
- Good: no source import edge; `devkit-dist` configuration stays free of `devkit_docs` module paths.
- Good: consumers get marker validation without configuration; a consumer suite without `contract` markers sees no
  change beyond an extra `--contract-index` option in `pytest --help`.
- Good: with no `required_plugins`, a virtual environment not re-synced after this lands still runs every unmarked
  suite; only modules carrying markers fail, with pytest's unregistered-marker error.
- Bad: a consumer whose tests already use their own `@pytest.mark.contract` fails collection after upgrading until
  it adds `-p no:devkit-contract`; the opt-out also drops the plugin's marker registration, so that consumer keeps
  its own `markers` declaration.
- Bad: `just test-dist` does not validate `devkit-dist` markers, nor the smoke foundation stage `devkit-core` markers;
  every workspace run does.
- Bad: a stale marker left by a rule rename in a docs-only change passes `just test-affected` (its selection does not
  re-collect marked tests) and fails the full CI run, which the user trusts as the gate.
- Consequence for the release: the change is breaking for consumers, so the release carrying it takes a minor
  bump (`ARCH-07-deployment` §1); the release preparer chooses the number, not Development.
- Risk: a stale virtual environment gives the generic unregistered-marker error with no hint to sync; the upgrade
  note says to sync (`uv sync` or `just init`) after upgrading.

## 6. Confirmation

- `pytester` tests of `devkit_docs.adapters.pytest_plugin` under `packages/devkit-docs/tests/`: an unresolved rule
  ID, a document ID without a rule fragment and a malformed marker each fail collection with the code, node ID,
  argument and the opt-out hint, serially (no test runs) and under `-n 2` (non-zero exit, the module does not
  run); a valid ID collects; a run without markers loads no project or index, also in a directory with no `.devkit/`
  and no Git; a marked test in a project with no capability documents fails with `DOCS_ID_UNRESOLVED`; with
  `-p no:devkit-contract` and the marker declared in ini, the same marked test collects without error.
- A test that reads every `[tool.pytest.ini_options]` in the workspace and asserts `--strict-markers` everywhere, no
  `required_plugins` anywhere, and the `contract` marker declaration only in `devkit-dist` and `devkit-core`.
- A `pytester` test runs a marked fixture under `-c` with the `devkit-dist` ini and `-p no:devkit-contract` and
  collects it without warning or error.
