# Distribute a repository skill

## 1. Inspect first

1. Find the repository root. Check `git status --short` where available.
   Inspect the root manifest, lockfile, local bundle entry points, selections, receipt and host copies.
   Check for an existing local provider even if its assets are unselected.
   Inspect the selected preset before adding a skill to it. Reuse the provider for matching skills.
   Preserve local edits, dependency groups, package sources, workflow, agents and other selections.
2. Check the proposed name against source directories, manifest IDs and projected names including global copies.
   On a collision or an edited projection, identify the owner and report the conflict before repair.
   Never overwrite a skill, edit managed files or projections, or install the result globally.
3. Explain only missing setup and its effects. Obtain any needed permission separately before changing it.
   Without approval, keep the proposed source in conversation and continue independent work.

## 2. When devkit is missing or incomplete

1. If an environment exists, inspect `uv run --no-sync devkit status --bundles` and
   `uv run --no-sync devkit config show`. Check `.devkit/config.toml` and `.devkit/installation.json`.
   Establish why a tracked file is missing before restoring it.
2. For interrupted sync follow its journal diagnostic and approved `uv run devkit sync --recover`.
   For a fresh clone with lock and receipt, restore with `uv sync --locked`, `uv run devkit sync --locked`
   and `uv run devkit sync --check`. On stale receipt or lock failure, diagnose version and source drift
   before proposing a refresh. Without a first receipt, resume first sync with existing settings.
3. For an empty repository, use Git, uv and Python 3.12 or newer.
   If needed, initialize Git and run `uv init --bare --python 3.12 --no-workspace --name <repo>` at the root.
   Ignore `.venv/` and `__pycache__/`.
   For distribution alone use `devkit-dist`. For Knowledge propose `devkit-docs`, which includes distribution,
   the harness with commit gates and the docs bundle. No delivery workflow is required.
   For a new Git dependency set `package=devkit-docs` or `package=devkit-dist` as approved and run

   ```sh
   uv add --no-build-package pyyaml --dev "$package @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/$package"
   ```

   For existing projects keep their source, ref and dependency group throughout.
   Skip satisfied dependencies. If docs is installed but disabled, propose adding only `docs:core`.
4. For first sync preview `uv run devkit sync --dry-run --agent codex` with the approved agent list
   (repeat `--agent` per host), then apply without `--dry-run`.
   Review the receipt, guidance, hooks and projection ignore warnings.
   If docs remains unavailable, report the missing support and proceed without Knowledge writes.

## 3. When a local devkit provider is needed

Reuse the repository's own content package if present.
Otherwise adapt this example for a unique bundle `orchard` and an importable module `orchard_devkit`.
Create `tools/orchard-devkit/pyproject.toml` and an empty `src/orchard_devkit/__init__.py` beside its bundle.

```toml
[project]
name = "orchard-devkit"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = []

[project.entry-points."devkit.bundles"]
orchard = "orchard_devkit"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/orchard_devkit"]
```

Use `tools/orchard-devkit/src/orchard_devkit/bundle` as `<source>`.
Start its `bundle.toml` with this header.

```toml
schema = 1
name = "orchard"
version = "0.1.0"
default_preset = "tasks"
```

## 4. Register and verify with devkit

Preserve existing selections and activation on edits and retries.
Limit registration, provider installation and preset addition (steps 1, 3 and 4) to authorized initial setup.
For an unselected match, validate and plan its source without enabling it.
In that case run projection checks only in an authorized isolated fixture and report the live projection gap.
If no such fixture is available, report the skipped checks and stop after step 2.

1. Under `<source>` add the skill directory. Append its asset to `bundle.toml`.
   Include the ID in the intended preset. Extend an existing list in place.

   ```toml
   [[assets]]
   id = "regenerate-fixtures"
   kind = "skill"
   source = "skills/regenerate-fixtures"
   invocation = "user"
   context_prerequisite = false

   [presets.tasks]
   assets = ["regenerate-fixtures"]
   ```

2. Run `uv run devkit bundle validate <source>` and `uv run devkit bundle plan <source> --preset <preset>`.
   Check the planned skill and reference paths. Repair within scope and repeat until valid.
3. For a new single-project provider run `uv add --dev --editable ./tools/orchard-devkit`.
   In a uv workspace instead include it in the members and root dev group with
   `orchard-devkit = { workspace = true }` under `[tool.uv.sources]`. Run `uv sync`.
4. If the preset is missing, preview `uv run devkit add orchard:tasks --dry-run`, then apply without `--dry-run`.
   Substitute the actual bundle and preset. Check for unrelated selections before applying.
5. Run `uv run devkit sync` and `uv run devkit sync --check`. Require exit 0.
   Check `uv run devkit status --bundles`, the receipt and the actual host copy including references.
   Inspect `.agents/skills/<name>/` for Codex or Antigravity and `.claude/skills/<name>/` for Claude Code.
   Check Codex implicit invocation is off, Claude model invocation disabled and the explicit trigger in the body.
6. Verify a fresh reader can invoke the projected skill and run its checks without the creator or this conversation.
   Follow local references and exercise required checks and an unaffected case on an authorized safe fixture.
   If only loading is safe, report just that and list unverified checks.
   Never count a fixture as proof of an untried real step.
   If blocked, preserve the source and report which setup, source and projection checks passed and what is missing.
   Recheck sources and permissions before retrying.
   Never claim readiness from a preview alone.
