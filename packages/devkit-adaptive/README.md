# devkit-adaptive

## Overview

The adaptive development orchestration kernel: the opt-in `adaptive-dev` kernel bundle and the `devkit adaptive`
commands. Command use needs neither bundle selection nor a development approach; the delegating Host runs the
commands, roles do not.

- Layer: Platform and delivery (`packages/`, `ARCH-05-1-containers`). Imports live under `devkit_adaptive`.
- Boundary: requires only `libs/` and `packages/` units (`devkit-core`, `devkit-advisory`, `devkit-dist`,
  `devkit-docs`); it brings the document system and harness without devkit-spec and never imports `devkit_spec`.

## Provides

- Commands: `devkit adaptive extensions`, `plan`, `boundary` and `context`. `plan` lists checks and never runs
  them; boundary records are untracked under the common Git directory, and the commands leave tracked files, the
  index and every worktree's status unchanged.
- Bundle `adaptive-dev` (preset `core` only): the `adaptive-dev` entry skill, its references and the `steer` skill, the `planner`,
  `implementer`, `reviewer`, `documenter` and `clarifier` role overlays, the current-context template and pointer
  guidance; it ships no subagent. The Host names an overlay as the role file of an essential-bundle generic
  subagent; a domain bundle adds roles, checks, gates and routes through `adaptive/extension.toml`.
- Public read modules: `features.extensions.usecases.resolve`, `features.boundary.usecases.changes` and
  `features.context.models.headings`.

## Install and Quick Start

After setup, try `/adaptive-dev Cut test time in half without losing coverage` even in an SDD project.
The Host uses `uv run devkit config task-approach` to retain this task's choice through delegation and resume.
See the [installation guide](../../guides/INSTALL_GUIDE.md#adaptive-development) to change the default for future work.

```bash
uv add --dev "devkit-adaptive @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-adaptive"
uv run devkit add adaptive-dev           # product iteration guidance
uv run devkit adaptive extensions show
```

## Steering an active task

Informal suggestions leave the current plan intact. Use `/steer note <idea>` for a reminder or
`/steer consider <idea>` for a decision by wrap-up. Use `/steer require <constraint>` for a binding
condition and `/steer redirect <direction>` to change priorities.

Use `/steer converge` to finish and verify existing results, leaving new ideas as notes.
Restoring the session preserves convergence. Only `/steer resume` lifts it while the task is active.
Use `/steer stop` to interrupt product work and preserve recovery information.

## Structure and Verification

- `src/devkit_adaptive/features/`: `extensions` (merged adaptive extensions of selected bundles, an unsynced source
  and `[tool.devkit-adaptive]`), `plan` (checks, roles and document targets per verification tier), `boundary`
  (per-task records, overlap and return audit) and `context` (`.devkit/adaptive-dev.md` headings and `Source:` line).
- `cli.py` mounts the group through `devkit.commands`; `base/errors` holds the stable advisories;
  `bundles/adaptive_dev/` is the kernel bundle.
- Tests: `tests/unit/`, `tests/integration/`, `tests/e2e/`; helpers and a fixture domain in `tests/support/`.
- Run `just test adaptive`.

## Documentation

- Capabilities: `CAP-DLV-adaptive-kernel`, `CAP-DLV-adaptive-development`; use case: `UC-advance-an-idea`.
- Design: `DESIGN-adaptive-extension-schema` (extension format).
- Architecture: `ARCH-05-2-components`; decision: `ADR-adaptive-kernel-recast`.
- Reference: [adaptive](../../docs/development/reference/adaptive.md) (command syntax, outputs and codes). The
  distribution is not a bundle snapshot source (`BUNDLE_SNAPSHOT_UNSUPPORTED`, `CAP-DIST-in-repo-bundles`).
