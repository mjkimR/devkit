---
sources:
  ARCH-05-3-command-plugins: 585dc5311bf973f538dcd2899ed922b2a22c2133
  ARCH-08-1-agent-output: 35a38a8e1b109cc0767ef01b1f5c0f1af72f7af3
  CAP-ADV-agent-advisory-protocol: 75a35cb5d91962b4b596ef94e91d194a924af6ef
  CAP-CLI-agent-cli-toolkit: 0a1d3328e7c7e94a9e4e3924f04977ab4e7f56cd
title: Agent-first CLI toolkit
---

# Agent-first CLI toolkit

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

Use `devkit-cli` to give a Click tool predictable output for agents. The [advisory protocol](advisory.md) supplies error codes and recovery instructions.

## Wrap a command

Put `@boundary` below the Click decorators. This command returns the number of paths the caller supplied.

```python
import click
from devkit_cli import Boundary, FORMAT_OPTION, echo_json, is_json

boundary = Boundary("mytool")


@click.command()
@click.argument("paths", nargs=-1)
@FORMAT_OPTION
@boundary
def count(paths: tuple[str, ...], output_format: str) -> None:
    if is_json(output_format):
        echo_json({"count": len(paths)})
    else:
        click.echo(f"[COUNT: paths={len(paths)}]")
```

Text mode puts results on stdout and advisories on stderr. With `--format json`, stdout carries one object including any advisories. A JSON-only command uses `@boundary(json_only=True)` and omits `@FORMAT_OPTION`.

## Test the boundary

Use `devkit_cli.testing.invoke` to check the exit code, `Outcome.json()` for structured results and `Outcome.codes()` for advisories.

- Exit `0` means success. Exit `1` indicates a negative result, or a warning promoted by `--strict`. Exit `2` means the command could not run.
- A flag overrides its environment setting. Only `1` enables `MYTOOL_QUIET`, `MYTOOL_VERBOSE` or `MYTOOL_STRICT`. Combining `-q` and `-v` yields `ARGUMENT_INVALID`.
- Raise `devkit.advisory.ArgumentError` for an invalid combination of arguments. A bug in the command becomes `UNEXPECTED_ERROR`. A closed stdout reader exits with `2` silently.

## Add a plugin or check the layout

A package can register a Click command under `devkit.commands`. The executable sees plugins installed in its own environment. Built-in names take precedence. Two different targets for the same plugin name cause `COMMAND_PLUGIN_INVALID` for that command. Keep imports cheap because root help loads plugin commands.

For your own tool, select `uv run devkit add cli-tool` from `devkit-catalog`. The default preset checks feature layout, layer dependencies, command boundaries, library output and heavy imports. Choose `cli-tool:guide` for guidance alone.

## Sources

- [ARCH-05-3-command-plugins](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-05-3-command-plugins.md)
- [ARCH-08-1-agent-output](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-08-1-agent-output.md)
- [CAP-ADV-agent-advisory-protocol](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/advisory/CAP-ADV-agent-advisory-protocol.md)
- [CAP-CLI-agent-cli-toolkit](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/cli/CAP-CLI-agent-cli-toolkit.md)
