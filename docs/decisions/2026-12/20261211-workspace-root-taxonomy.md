---
id: ADR-workspace-root-taxonomy
title: Workspace root taxonomy
summary: We place each workspace unit under a role-based two-level root with checked dependency boundaries and rename packages/devkit to packages/devkit-agt, making roles visible from the tree and accepting one subdirectory URL break at 0.2.0.
proposal: SPEC-workspace-layout-and-docs
supersedes:
  - ADR-package-ownership-and-release-version
  - ADR-internal-repository-viewer
status: accepted
created_at: 2026-12-11
---

# [ADR-workspace-root-taxonomy] Workspace root taxonomy

## 1. Context & Problem Statement

All 13 workspace distributions sit in one flat `packages/` directory: libraries, platform and delivery engines,
zero-dependency content bundles and optional CLI plugins. Only `tools/devkit-dev` and the non-member
`models/devkit-embed` stand apart. `packages/devkit` holds the `devkit-agt` distribution. The 0.2.0 release already
breaks compatibility, so the layout can change once. Directory depth is load-bearing: `Path(__file__).parents[N]`
lookups and the `../../models/devkit-embed` path assume `<root>/<unit>`.

## 2. Decision Drivers

- Humans and agents tell each unit's role and dependency boundary from the tree and from one taxonomy.
- Adding a unit needs minimal wiring: package roots are declared once.
- The two-level depth, distribution names, import names, CLI commands and bundle IDs stay unchanged.
- Git `subdirectory=` consumers change paths at most once, at 0.2.0.

## 3. Considered Options

- **Role-based roots** (`libs/`, `packages/`, `bundles/`, `extensions/`, plus `tools/`, `models/`, `examples/`):
  roles are visible from the tree; a later reclassification moves a directory and breaks its URL again.
- **Fewer roots** (runtime code, content, internal): fewer moves and a coarser, more stable split; libraries and
  plugins are no longer distinguishable from the tree.
- **One flat root with the rename only**: the cheapest option and the most stable URLs; roles are visible only in
  documentation.

## 4. Decision Outcome

The user chose role-based roots, with `devkit-starter` kept as a released wheel under `bundles/`.

- Each workspace unit lives at `<root>/<distribution-name>/` under the root its role names. `[tool.uv.workspace]
  members` in the root `pyproject.toml` is the single declaration of member roots, and repository scripts and
  devkit-dev rules derive their roots from it. `models/` and `examples/` are not members.
- `libs/` holds libraries that depend on nothing outside `libs/`. `packages/` holds the platform and delivery engines.
  `bundles/` holds content-only wheels with no runtime dependency other than content bundles. `extensions/` holds
  `devkit.commands` plugins that nothing outside `extensions/` depends on. The devkit-dev architecture rule checks
  these boundaries over each member's `[project]` `dependencies` and `optional-dependencies`. Each requirement maps
  to a member's root or a `[tool.uv.sources]` path; third-party names, development-only dependency groups and imports
  are outside the check.
- `packages/devkit` becomes `packages/devkit-agt`, so every directory name equals its distribution name.
- `ARCH-05-1-containers` owns the taxonomy; other hubs link it.
- Supersedes in part `ADR-package-ownership-and-release-version`: the clause that keeps `devkit-agt` in
  `packages/devkit` so `#subdirectory=packages/devkit` keeps working, the non-goal of renaming `packages/devkit`, and
  the `subdirectory=` paths inside the documented harness install directive and tool-installation forms. Those forms
  keep their shape with the new paths. All other decisions remain in force.
- Supersedes in part `ADR-internal-repository-viewer`: the location clauses placing `devkit-viewer` and its frontend
  under `packages/devkit-viewer/`; they move to `extensions/devkit-viewer/`. All other decisions remain in force.

## 5. Consequences

- Every `subdirectory=` URL that names a moved or renamed unit changes at 0.2.0. Earlier commits and release wheels
  keep working. External editable installs need a one-time path update.
- Reclassifying a unit later moves its directory and breaks its URL again. The checked boundaries make a
  misclassification fail early, not silently.
- Historical ADR bodies and `specs/` keep the old paths as records.

## 6. Confirmation

- `devkit rules check` passes, including `RULE-code-entrypoints` and the architecture rule with its root boundary
  check.
- Discovery in `scripts/` and devkit-dev tests fails loudly when a declared root matches nothing.
- With the exclusions `--glob '!specs/**' --glob '!docs/decisions/**' --glob '!docs/proposals/**'
  --glob '!docs/materials/**' --glob '!handbook/**'`,
  ``rg -n 'subdirectory=packages/devkit([`"#'"'"' ]|$)'`` and
  `rg -n 'packages/devkit-(advisory|cli|core|essential|catalog|starter|dispatch|viewer)\b'` match only the 0.2.0
  migration table of `guides/INSTALL_GUIDE.md` and, inside `scripts/releases/pending.json`, only its embedded
  `baseline` record: the immutable v0.1.7 inventory that `ADR-coordinated-0-2-0-baseline` keeps.
