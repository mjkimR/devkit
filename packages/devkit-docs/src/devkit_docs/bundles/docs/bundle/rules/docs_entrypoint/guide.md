# [RULE-docs-entrypoint] Shared area READMEs

## 1. Overview

Both docs presets require the six shared area READMEs to match the installed docs bundle.
The linter reports errors and leaves files untouched, including during `devkit rules fix`.

## 2. Cause of Violation

An area README is missing, differs from the installed copy or cannot be read safely.
The check rejects symlinks in the path and directories in place of files.

## 3. Remediation

1. Back up any conflicting files. Resolve unsafe paths before writing anything in the area.
2. Move project-specific notes into a sibling `LOCAL.md`, preserving any existing notes.
3. Move the conflicting README aside and run `uv run devkit sync` to install the shared copy.
4. Rerun `uv run devkit rules check`.

## 4. Configuration

The rule has no settings. It covers the README in each of `docs/behavior/capabilities/`,
`docs/behavior/usecases/`, `docs/behavior/ux/`, `docs/direction/decisions/`,
`docs/reference/materials/` and `docs/system/architecture/`.

## 5. Exceptions

The project owns `docs/README.md`, local notes and Steering guidance. This check skips them.
