# devkit-dev

## Overview

Repository-only development package and convention bundle: the project structure and layering checks of this
repository, the release handbook playbook and the viewer verification skill. Layer: Repository tooling (`tools/`,
`ARCH-05-1-containers`). Boundary: it may not require an `extensions/` member, and no product runtime package depends
on it; its rules, playbook and skill are separate from the reusable assets shipped to consumers.

## Provides

| Asset | Preset | Purpose |
| --- | --- | --- |
| `project-structure`, `testing` instructions | `structure` (default) | Package and layer convention, test boundary categories, executable bundle placement |
| `architecture` rule | `structure` | Checks `.devkit/architecture.toml`, feature dependencies and member requirement roots by AST, without importing inspected modules ([guide](src/devkit_dev/bundle/rules/architecture/guide.md)) |
| `usecase-boundaries` rule | `structure` | Enforces typed `BaseUseCase.execute` at CLI, HTTP and adapter execution boundaries ([guide](src/devkit_dev/bundle/rules/usecase-boundaries/guide.md)) |
| `handbook` playbook | `handbook` | On-request refresh of the release handbook during release preparation (`CAP-DLV-release-handbook`); its script is the root `scripts/handbook.py` (`just handbook ...`) |
| `viewer-verify` skill | `viewer` | Operates the viewer in a real browser and returns evidence that a page change works; its script creates the fixture repository |

The `architecture` rule always examines the complete declared graph, also when only selected files change, because a
public facade or manifest change can affect other packages. Template size budgets are a separate check. Neither rule
is a runtime approval or authorization mechanism; computed dispatch and semantic side effects still need review.

## Install and Quick Start

devkit-dev is published in the release inventory but is not a consumer install target. In this repository it is a
workspace member and root development dependency, so `uv sync` installs it, and `.devkit/config.toml` selects it as
an in-repo bundle like any other (`[presets] devkit-dev = ["structure", "handbook", "viewer"]`;
`CAP-DIST-in-repo-bundles`):

```sh
uv sync
uv run devkit rules check
```

## Structure and Verification

- `src/devkit_dev/bundle/`: `bundle.toml`, `instructions/`, `playbooks/`, `skills/` and one plugin package per rule under
  `rules/<rule>/` (`rule.py`, `facts.py`, `guide.md`, `tests/`).
- `src/devkit_dev/source_index.py`: the module walk over `.devkit/architecture.toml` the structure rules share.
- Shared test helpers may live in a named `devkit_dev.testing` module only when several devkit packages need them,
  consumed from tests through development dependencies; package-specific helpers stay in that package's
  `tests/support/`. Do not create a test framework before there is a shared need.
- `tests/integration/`: bundle resources and citations, the architecture rule over this repository, and
  `test_handbook_script.py` for the handbook script and the release-build check.
- Run `just test dev`; `uv run pytest tools/devkit-dev -q` runs the package tests with the rules' embedded tests.

## Documentation

- Architecture: `ARCH-05-1-containers`, `ARCH-05-2-components`.
- Capabilities: `CAP-DIST-in-repo-bundles`, `CAP-DLV-release-handbook`.
- Decision: `ADR-workspace-root-taxonomy`.
- Development approach: `CAP-DLV-project-policy`.
