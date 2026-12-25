# devkit-advisory

## Overview

The Python library of the `CAP-ADV-agent-advisory-protocol`: `devkit.advisory`, agent-directed errors, warnings and
notices with stable codes and deterministic `[ACTION]` directives. It is the lowest unit of the foundation and runtime
libraries layer (`libs/`, `ARCH-05-1-containers`).

Dependency boundary: Python 3.12 or later and the standard library only; it requires nothing outside `libs/` and
imports no other devkit module.

Other repositories import it at runtime (with `devkit-cli` for their click tools), so it ships on its own: a service or
library depends on `devkit-advisory`, and its development tooling on `devkit-dist` or `devkit-agt`, which pin the
exact selected version of this package (`ARCH-07-deployment`). `devkit.advisory` is a PEP 420 namespace package, so
the import is `from devkit.advisory import AdvisoryError` either way.

## Provides

- `AdvisoryError` and `ArgumentError`: exceptions carrying an advisory.
- `Advisory`, `ExitCode`, `Level`, `ActionMode`, `Actor`, `Retry` and `ACTION_TEXT`: the protocol types and their
  rendering as sentinel blocks, JSON and RFC 7807.
- No entry points and no CLI.

## Install and Quick Start

No package index hosts the wheel. Install it from Git at a release tag, or by the wheel URL a release inventory names
(see the [install guide](../../guides/INSTALL_GUIDE.md)):

```bash
uv add "devkit-advisory @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=libs/devkit-advisory"
```

```python
from devkit.advisory import AdvisoryError

raise AdvisoryError("config file is missing", code="CONFIG_MISSING")
```

## Structure and Verification

- `src/devkit/advisory/`: `error.py` (exceptions), `types.py` (enums), `advisory.py` (the advisory model, mode
  derivation and rendering).
- `tests/unit/` covers the model and rendering; `tests/integration/` the package contract.
- Run `just test devkit-advisory`.

## Documentation

- `CAP-ADV-agent-advisory-protocol`: the protocol this library implements.
- `ARCH-08-1-agent-output`: where advisories sit in a command's output; `ARCH-08-cross-cutting`: how devkit modules
  raise and return them.
- `ARCH-05-1-containers` and `ARCH-07-deployment`: packaging, versioning and pins.
- [advisory reference](../../docs/reference/development/reference/advisory.md): the API, its compatibility promise and the
  `advisory` guide bundle that `devkit` deploys for it.
