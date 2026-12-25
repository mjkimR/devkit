# devkit-core

## Overview

The shared foundation of devkit in the independent `devkit_core` package: filesystem and Git primitives, shared
contracts and errors that application packages build on. It belongs to the foundation and runtime libraries layer
(`libs/`, `ARCH-05-1-containers`).

Dependency boundary: `devkit-advisory` and PyYAML only; it requires nothing outside `libs/` and has no CLI, entry
points, project configuration, installation receipts, host runtime or dependency on a devkit application package.
Configuration, receipt policy and CLI helpers remain in `devkit-dist`.

## Provides

- `devkit_core.core`: atomic file writes, locks, paths, Git execution, deadlines, frontmatter and the shared LibYAML
  safe parser, plugin loading, extension dispatch and logging.
- `devkit_core.base.errors`: the shared foundation errors (`DevkitCoreError` and its subclasses).
- `devkit_core.base.usecase.BaseUseCase`: identifies application entrypoints through an abstract `execute` method;
  concrete synchronous or asynchronous operations declare their own argument and result types. It adds no execution
  or authorization policy.

The dependency direction is `core -> base`: `devkit_core.base` imports only the standard library, `devkit.advisory` and
its own contracts. Types tied to an implementation (such as `Frontmatter` and `PluginPackage`) stay with that
implementation.

## Install and Quick Start

`devkit-dist` and the application packages install it as a dependency. To install it alone from Git at a release tag
(see the [install guide](../../guides/INSTALL_GUIDE.md)):

```bash
uv add "devkit-core @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=libs/devkit-core" \
  "devkit-advisory @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=libs/devkit-advisory"
```

```python
from devkit_core.core.files import atomic_write_text

atomic_write_text(path, "content\n")
```

## Structure and Verification

- `src/devkit_core/base/` (contracts and errors) and `src/devkit_core/core/` (one module per primitive).
- `tests/unit/` and `tests/integration/` mirror `base/` and `core/`; behavior tests travel with their implementation,
  and package contract tests enforce independent ownership and imports. Helpers live in `tests/support/`.
- Run `just test core`, `just lint-check devkit-core` and `just check devkit-core` from the repository root.

## Documentation

- `ARCH-05-1-containers`: the package and its layer; `ARCH-05-2-components`: the `BaseUseCase` contract and feature
  layering.
- `CAP-ADV-agent-advisory-protocol`: the advisories its errors carry.
- [core reference](../../docs/reference/development/reference/core.md): every module and error.
