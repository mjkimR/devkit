# devkit-cli

## Overview

The agent-first command-line boundary of `devkit`, for any click tool: `devkit_cli`. A command wrapped by it reports
the way `devkit` does (`ARCH-08-1-agent-output`): its result on stdout as `[KIND: ...]` lines or one JSON object under
`--format json`, advisories as Agent Advisory Protocol blocks on stderr, exit codes `0` success, `1` negative result,
`2` could not run, and `-q`/`-v`/`--strict` on every command. It belongs to the foundation and runtime libraries layer
(`libs/`, `ARCH-05-1-containers`).

Dependency boundary: Python 3.12 or later, `click` and `devkit-advisory`; it requires nothing else outside `libs/` and
imports nothing else, so it adds only click's own import time.

`devkit-dist` builds the `devkit` command line on it and tools in other repositories depend on it at runtime, so it is
a semver contract versioned when its shipped payload or exact internal pins change (`ARCH-07-deployment`). The opt-in
`cli-tool` bundle of `devkit-catalog` is the structure guide and rules for a tool built on it.

## Provides

This table is the package's API reference; `CAP-CLI-agent-cli-toolkit` specifies the behavior in full.

| Name | Purpose |
| --- | --- |
| `Boundary(name, *, env_prefix=None, log=None)` | The decorator (`@boundary`, `@boundary(json_only=True)`): output options, error rendering, `[INFO]` logs under `-v`, UTF-8 output, exit `2` on a closed reader |
| `FORMAT_OPTION`, `is_json` | `--format text\|json` |
| `echo_json`, `render_json`, `echo_notices`, `exit_on_warnings` | One compact JSON object (and its text, for size budgets); returned warnings and notices after the result; `--strict` |
| `exit_on_problems`, `highest_exit_code`, `report_exit_code` | Exit codes of commands that collect problems |
| `OutputSettings`, `output_settings`, `Reported` | The running command's options; an error whose JSON result is already printed |
| `LazyGroup` | Subcommands imported only when they run |
| `utf8_output()` | Make stdout and stderr UTF-8 with `backslashreplace`, as the boundary does, for a command whose stdout bypasses it (a host's native protocol) |
| `devkit_cli.testing.invoke` | Tests: run a command and read `exit_code`, `stdout`, `stderr`, `json()` and `codes()` |

Semantic argument checks raise `devkit.advisory.ArgumentError` (`ARGUMENT_INVALID`) through the boundary; click
parses syntax only.

## Install and Quick Start

No package index hosts the wheel. Install it from Git at a release tag together with `devkit-advisory` from the same
tag, or by the wheel URLs one release inventory names (see the [install guide](../../guides/INSTALL_GUIDE.md)):

```bash
uv add "devkit-cli @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=libs/devkit-cli" \
  "devkit-advisory @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=libs/devkit-advisory"
```

```python
import click
from devkit_cli import FORMAT_OPTION, Boundary, LazyGroup, echo_json, echo_notices, exit_on_warnings

boundary = Boundary("mytool")  # logger "mytool"; MYTOOL_QUIET, MYTOOL_VERBOSE, MYTOOL_STRICT


@click.group(cls=LazyGroup, lazy_commands={"report": "mytool.features.report.cli:report"})
def cli() -> None:
    """mytool: ..."""


@cli.command()
@FORMAT_OPTION
@boundary
def scan(output_format: str) -> None:
    result = ScanUseCase().execute()  # returns data and its notices; raises AdvisoryError on failure
    if output_format == "json":
        echo_json({"files": result.files, "notices": [n.to_dict() for n in result.notices]})
    else:
        click.echo(f"[SCAN: files={len(result.files)}]")
    echo_notices(result.notices)
    exit_on_warnings(result.notices)
```

## Structure and Verification

- `src/devkit_cli/`: `boundary.py` (`Boundary`, `utf8_output`), `output.py` (format option, output settings, JSON,
  notices, exit codes), `lazy.py` (`LazyGroup`), `testing.py` (`invoke`).
- `tests/integration/` covers the boundary, lazy loading and the package contract.
- Run `just test cli`.

## Documentation

- `CAP-CLI-agent-cli-toolkit`: the toolkit's behavior; `CAP-ADV-agent-advisory-protocol`: the advisories it renders.
- `ARCH-08-1-agent-output`: the output contract; `ARCH-05-1-containers` and `ARCH-07-deployment`: packaging and
  versioning.
- [core reference](../../docs/reference/development/reference/core.md): `devkit_dist.adapters.cli`, this boundary bound to
  `devkit`.
