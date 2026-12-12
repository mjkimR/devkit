# devkit-dispatch

## Overview

Cross-agent dispatch for devkit: `devkit codex`, a headless runner for the Codex CLI, and the user-invoked
`orchestrate-codex` bundle, which lets a lead agent dispatch work to a Codex run from the user's global devkit tool.
Layer: Optional CLI extensions (`extensions/`, `ARCH-05-1-containers`), mounted under the `devkit` command line
through the `devkit.commands` entry point. Boundary: nothing outside `extensions/` may require it.

## Provides

| Entry point | Purpose |
| --- | --- |
| `devkit codex run` / `resume <session-id>` | Start or continue one `codex exec --json` session and print its filtered result |
| `devkit codex status` | List the current user's live runs, without prompt, command or message text |
| `devkit codex fingerprint` | Print a read-only digest of HEAD, the index and the working tree (`not-git` outside Git) |
| `orchestrate-codex` bundle | User-invoked skill that calls `devkit codex` through the global tool's executable |

Every command takes `--format text|json`; options, sentinel lines, error codes, environment variables and the state
directory are in the [dispatch reference](../../docs/development/reference/dispatch.md).

## Install and Quick Start

The command is meant for use outside a project, so it ships in the global tool closure: the `tool` release variant
installs `devkit-dist` with `devkit-agt`, `devkit-essential` and `devkit-dispatch` (`ARCH-07-deployment`). From Git:

```sh
uv tool install --no-build-package pyyaml "devkit-dist @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-dist" \
  --with "devkit-agt @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-agt" \
  --with "devkit-essential @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=bundles/devkit-essential" \
  --with "devkit-dispatch @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=extensions/devkit-dispatch"
devkit codex run --cd . --sandbox workspace-write --model luna --effort high --prompt "..."
```

See [INSTALL_GUIDE](../../guides/INSTALL_GUIDE.md) for release variants.

## Structure and Verification

- `src/devkit_dispatch/features/codex/`: `cli/` is the click group; `usecases/` holds run (and resume), status and
  fingerprint; `services/` model resolution, argument checks, the `codex exec` command line and the event filter;
  `repositories/` the models cache, state directory and locks, Git fingerprint, Codex process and raw log; `models/`
  the errors, run request and result and status record.
- `src/devkit_dispatch/bundles/orchestrate_codex/`: the `orchestrate-codex` bundle.
- `tests/`: unit tests per service and integration tests against a stub Codex executable
  (`tests/support/dispatchsupport/`); no test calls the real Codex service.
- Run `just test dispatch`.

## Documentation

- Capability: `CAP-DLV-codex-dispatch`.
- Architecture: `ARCH-05-1-containers`, `ARCH-05-3-command-plugins`, `ARCH-07-deployment`.
- Decision: `ADR-global-tool-dispatch-invocation`.
- Reference: [dispatch](../../docs/development/reference/dispatch.md).
- Development approach: `CAP-DLV-project-policy`.
