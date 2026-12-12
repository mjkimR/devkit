# devkit-catalog

## Overview

Opt-in content bundles for `devkit sync`. Installing the wheel makes every bundle below available, but none declares
`auto_select`: a bundle is deployed only once the project selects it with `devkit add`, and a preset picks its
assets. Layer: Content bundles (`bundles/`) in `ARCH-05-1-containers`. Boundary: requires nothing outside `bundles/`
(its one runtime requirement is devkit-essential with an exact `==` pin; shipped rule modules run inside the
devkit-agt rule engine, where `devkit-agt` is installed).

## Provides

| Bundle | Presets (default first) | Purpose | Owner |
| --- | --- | --- | --- |
| `deep-research` | `core` | Explicit `/discovery` for half-formed ideas and bounded research retained as `docs/materials/` evidence, under either development approach | `CAP-DLV-deep-research`, `CAP-DLV-idea-discovery` |
| `app-uiux-improve` | `core` | User-invoked UI/UX improvement for software interfaces ([usage guide](../../guides/bundles/app-uiux-improve.md)) | `CAP-DLV-uiux-improvement` |
| `design-explore` | `core` | User-invoked general solution design with optional premise exploration; conversation-first result | `CAP-DLV-design-exploration` |
| `pilot-debrief` | `core` | User-invoked debrief of one agent session's workflow friction, with an optional start-mode observation log | `CAP-DLV-pilot-debrief` |
| `response-style` | `all` | Answer-first user-facing replies with a configurable conversation `language` variable | `CAP-DIST-content-packages` |
| `command-design` | `core` | Creation-time guidance for necessary justfile, CLI and MCP entry points; one conditional instruction | `CAP-HARN-command-design` |
| `cli-tool` | `all`, `guide` | Structure guide and rules for agent-facing click tools on `devkit-cli` | `CAP-CLI-agent-cli-toolkit` |

Catalog skills that delegate find the `role-worker` subagent that the `essential` bundle of devkit-essential ships.
Without that bundle (a deselected `essential` bundle, a selection without its `subagents` preset, or a host without
its projection) they stop the delegation and report the cause, such as the deselected `essential` bundle; no other
subagent type takes its place. Adaptive development ships in
[devkit-adaptive](../../packages/devkit-adaptive/README.md).

## Install and Quick Start

See [INSTALL_GUIDE](../../guides/INSTALL_GUIDE.md) and [Bundle Recommendations](../../guides/install/bundle-recommendations.md).

```bash
uv add --dev "devkit-catalog @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=bundles/devkit-catalog"
uv run devkit status --bundles                       # catalog bundles are listed as unselected
uv run devkit add response-style                     # an opt-in catalog bundle
uv run devkit add deep-research                      # the research bundle with the explicit /discovery entry
```

## Structure and Verification

- `src/devkit_catalog/<module>/bundle/`: one bundle per module (`deep_research`, `app_uiux_improve`,
  `design_explore`, `pilot_debrief`, `response_style`, `command_design`, `cli_tool`); `cli_tool` rule tests sit in
  `bundle/rules/<rule>/tests/`.
- `tests/integration/bundles/`: manifest and per-bundle tests; `tests/e2e/bundles/<module>/`: installed-consumer
  tests.

```bash
just test catalog
```

## Documentation

- `CAP-DIST-content-packages`: catalog packaging, the essential pin and the `response-style` bundle.
- `CAP-DIST-manifest-spec`: the bundle manifest.
- Per-bundle owners: see the Provides table.
- `ARCH-05-4-distribution-components`: distribution components.
- Reference: [distribution](../../docs/development/reference/distribution.md).

## Adding a bundle

A catalog bundle holds content only: instructions, playbooks, skills, documents, guidance fragments, rules and
declarative hooks using installed devkit handlers. A bundle that needs devkit code (a gate, a workflow check, a
command) belongs in `devkit-agt` instead. The tests load the bundles with the manifest reader of `devkit-dist`; rule
tests use the rules engine of `devkit-agt`.

1. Create `src/devkit_catalog/<module>/__init__.py` (empty) and `src/devkit_catalog/<module>/bundle/bundle.toml`
   with the package version.
2. Register it under `[project.entry-points."devkit.bundles"]` with the bundle name as the entry point name.
3. Declare a `default_preset`; never declare `auto_select`.
4. Add a row to the Provides table above and to the recommendation table in
   [Bundle Recommendations](../../guides/install/bundle-recommendations.md), with the signal that warrants it.

`tests/integration/bundles/test_bundles.py` enforces the entry point, version, opt-in and naming rules. See
`CAP-DIST-content-packages` and `CAP-DIST-manifest-spec`.
