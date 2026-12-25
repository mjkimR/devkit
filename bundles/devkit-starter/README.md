# devkit-starter

## Overview

Example content-only wheel for `devkit sync`: its registered resource module holds `bundle/bundle.toml`, an
instruction and a playbook, and this package is the starter bundle's only copy. Layer: Content bundles (`bundles/`)
in `ARCH-05-1-containers`. Boundary: requires nothing outside `bundles/`; the wheel declares no runtime dependency and
runs no rule code.

## Provides

- The `starter` bundle (default preset `daily`): one instruction and one playbook whose generated entry skill
  `devkit sync` projects for every agent target by default (Codex, Claude Code and Antigravity); narrow the targets
  with `--agent codex` or `--agent claude-code`.

## Install and Quick Start

Content bundles need only `devkit-dist`, which deploys them; a project that uses the harness declares `devkit-agt`
instead. See [INSTALL_GUIDE](../../guides/INSTALL_GUIDE.md) for the full dependency set.

```bash
uv add --dev "devkit-dist @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-dist" \
  "devkit-starter @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=bundles/devkit-starter"
uv run devkit add starter   # records starter = "daily" (the default preset)
```

## Structure and Verification

- [`src/devkit_starter/bundle/`](src/devkit_starter/bundle): `bundle.toml`, `instructions/` and `playbooks/`.
- `tests/integration/bundles/`: loads the bundle with devkit-dist's manifest reader.

```bash
just test starter
```

## Documentation

- `CAP-DIST-content-packages`: content wheel contract, installation and dependency boundaries.
- `CAP-DIST-manifest-spec`: the bundle manifest.
- `ARCH-05-4-distribution-components`: distribution components.
- Reference: [distribution](../../docs/reference/development/reference/distribution.md).
