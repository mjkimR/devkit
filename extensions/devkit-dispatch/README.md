# devkit-dispatch

## Overview

The optional wheel offers `devkit dispatch` for independent agent turns, `devkit codex` for headless Codex and the user-invoked
`orchestrate-codex` bundle, which lets a lead agent dispatch work to a Codex run from the user's global devkit tool.
Layer: Optional CLI extensions (`extensions/`, `ARCH-05-1-containers`), mounted under the `devkit` command line
through the `devkit.commands` entry point. Boundary: nothing outside `extensions/` may require it.

## Provides

| Entry point | Purpose |
| --- | --- |
| `devkit dispatch run` / `parallel` / `compare` / `resume` | Submit independent jobs or continue a known session through acpx |
| `devkit dispatch status` / `stop` | Inspect private evidence or request a targeted stop |
| `devkit codex run` / `resume <session-id>` | Start or continue one `codex exec --json` session and print its filtered result |
| `devkit codex status` | List the current user's live runs, without prompt, command or message text |
| `devkit codex fingerprint` | Print a read-only digest of HEAD, the index and the working tree (`not-git` outside Git) |
| `orchestrate-codex` bundle | User-invoked skill that calls `devkit codex` through the global tool's executable |

Every command takes `--format text|json`; options, sentinel lines, error codes, environment variables and the state
directory are in the [dispatch reference](../../docs/reference/development/reference/dispatch.md).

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

## Agent dispatch alpha

`devkit dispatch` runs one foreground batch in private local working directories on POSIX.
The wheel includes a Node bridge. Help, status, stop and the separate `devkit codex` group work
without the Node runtime. The alpha does not install, update or authenticate an agent.

1. Install Node 22.13.0 or newer. Use a private npm prefix outside any checkout.
   Check the executable link after installing the pinned runtime. Keep only the adapters you need.

   ```sh
   prefix="$HOME/.local/dispatch"
   node --version
   npm install --global --prefix "$prefix" acpx@0.24.0
   readlink "$prefix/bin/acpx"
   npm install --global --prefix "$prefix" pi-acp@0.0.36
   ```

   The link must resolve to the package's `dist/cli.js`. The bridge imports the declared
   `./runtime` export. Keep the link intact.

2. Install and sign in to each selected agent separately. Check access under the same account and
   home directory. A subscription, API billing, available models and image tools are separate checks.

   | Target | Trusted programs | Before submitting |
   | --- | --- | --- |
   | `pi` | `pi-acp` and `pi` | Check `pi --version` (0.99.0 or newer for pi-acp 0.0.36) and the selected provider in Pi. Dispatch sets `PI_ACP_PI_COMMAND` to the selected Pi executable. |
   | `codex` | `codex-acp` from `@agentclientprotocol/codex-acp` and `codex` | Check `codex login status`. Dispatch sets `CODEX_PATH` to the selected Codex executable. |
   | `antigravity` | `agy` | Check `agy acp --help` and your Antigravity sign-in. The command must support `agy acp` over stdio. |
   | `claude` | `claude-agent-acp` from `@agentclientprotocol/claude-agent-acp` | Check the adapter's Claude login requirements and model access. |

3. In `~/.config/devkit/dispatch.toml`, set `bin_dirs` to absolute trusted directories containing
   Node, the npm bin link, the adapters and underlying executables. Replace both example paths.
   See the [dispatch reference](../../docs/reference/development/reference/dispatch.md) for model profiles,
   presets, JSON jobs, status, stop and exact resume.

   ```toml
   bin_dirs = ["/Users/example/.local/dispatch/bin", "/opt/homebrew/bin"]
   ```

   ```sh
   uv run devkit dispatch --help
   uv run devkit dispatch run --target pi --prompt "Review the contrast" --image screen.png --format json
   uv run devkit dispatch compare --target codex --target antigravity --prompt "Review the labels" --image screen.png
   ```

Submissions can send supplied data to providers and incur charges. ACP callbacks for file access and
terminal execution are disabled and permission requests denied. Upstream agents retain their own tools
and network access. Choose trusted programs and review inputs. Stored answers and artifacts can contain
sensitive material. Keep the state directory private. Live login, costs, tool behavior, model identity,
cancellation and session continuity depend on the adapter and provider.


## Structure and Verification

- `src/devkit_dispatch/features/dispatch/` contains the independent Click group, foreground use case,
  launcher, state and artifact repositories and packaged Node bridge.

- `src/devkit_dispatch/features/codex/`: `cli/` is the click group; `usecases/` holds run (and resume), status and
  fingerprint; `services/` model resolution, argument checks, the `codex exec` command line and the event filter;
  `repositories/` the models cache, state directory and locks, Git fingerprint, Codex process and raw log; `models/`
  the errors, run request and result and status record.
- `src/devkit_dispatch/bundles/orchestrate_codex/`: the `orchestrate-codex` bundle.
- `tests/`: unit tests per service and integration tests against a stub Codex executable
  (`tests/support/dispatchsupport/`); no test calls the real Codex service.
- Run `just test dispatch`.

## Documentation

- Capabilities include `CAP-DLV-agent-dispatch` and `CAP-DLV-codex-dispatch`. See `ADR-dispatch-acpx-runtime`.
- Architecture: `ARCH-05-1-containers`, `ARCH-05-3-command-plugins`, `ARCH-07-deployment`.
- Decision: `ADR-global-tool-dispatch-invocation`.
- Reference: [dispatch](../../docs/reference/development/reference/dispatch.md).
- Development approach: `CAP-DLV-project-policy`.
