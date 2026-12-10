---
name: in-repo-bundle
description: Read before adding repository-specific rules, skills, playbooks, instructions, subagents, workflows, gates, guidance, documents or hooks, choosing an asset's kind, deciding where such assets belong, or copying a shared content provider into the repository.
---

# Repository-owned assets as an in-repository bundle

Ship assets that belong to one repository as a content package inside it,
installed as a development dependency. To copy a shared private content
provider into the repository instead, or refresh such a copy, offer the
`devkit/content-snapshot` playbook (`uv run devkit playbook get
devkit/content-snapshot`) and run it once the user confirms.

The package layout:

```text
tools/<repo>-devkit/
  pyproject.toml
  src/<repo>_devkit/
    __init__.py                     # empty docstring; no runtime code
    bundle/
      bundle.toml
      AGENTS.md                     # optional constitution
      rules/<slug>/                 # rule.py, guide.md, tests/
      skills/<slug>/SKILL.md
      playbooks/<slug>.md
      instructions/<slug>.md
```

```toml
# tools/<repo>-devkit/pyproject.toml
[project]
name = "<repo>-devkit"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = []

[project.entry-points."devkit.bundles"]
<repo> = "<repo>_devkit"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/<repo>_devkit"]
```

```toml
# bundle/bundle.toml
schema = 1
name = "<repo>"          # unique among installed bundles; equals the entry point name
version = "0.1.0"
default_preset = "all"

[[assets]]
id = "<slug>"
kind = "rule"
source = "rules/<slug>"
```

In a uv workspace, add the package to the dev group next to the devkit
requirement. Declare `devkit-agt` instead of `devkit-dist` when the bundle ships
rule, gate or workflow assets; it brings `devkit-dist`.

```toml
# pyproject.toml at the repository root
[tool.uv.workspace]
members = ["tools/*"]

[dependency-groups]
dev = ["devkit-dist", "<repo>-devkit"]

[tool.uv.sources]
devkit-dist = { git = "https://github.com/mjkimR/devkit.git", subdirectory = "packages/devkit-dist" }
"<repo>-devkit" = { workspace = true }
```

In a single project, run `uv add --dev --editable ./tools/<repo>-devkit` instead.
Then run `uv sync` and `uv run devkit add <repo>`.

- After editing a source under `bundle/`, run `uv run devkit sync`; the version
  stays, because sync compares file hashes.
- Change the repository's own assets at their source, not through an override.
- Once other repositories depend on the package, bump `version` in `bundle.toml`
  with every change.

## Choosing an asset kind

Choose the kind from what the content is, not from how often it is needed:

```text
Can a program verify the invariant with certainty?            -> rule      rules/<slug>/
Must it run at a Git hook stage and block a commit?           -> gate      gates/<slug>/
Is it a tool or script directory the agent executes?          -> skill     skills/<slug>/SKILL.md
Is it a delegated persona?                                    -> subagent  subagents/<slug>.md
Is it a recurring multi-stage delivery flow?                  -> workflow  one Markdown definition
Is it a procedure for an occasional task?                     -> playbook  playbooks/<slug>.md
Does every task of the bundle need it, read before anything?  -> AGENTS.md (constitution)
Otherwise (policies, standards, judgment criteria)            -> instruction  instructions/<slug>.md
```

Three kinds sit outside the tree: `document` (read by path; with `seeded = true`
a scaffold the project owns after the first sync), `guidance` (a pointer line in
the root `AGENTS.md` block for a moment no skill marks) and `hook` (a handler
the agent host calls at a native event).

- Write a rule when a check can be decided mechanically, even if a sentence is
  shorter, because a rule costs no context and runs in gates.
- Keep the constitution and guidance to what every task needs, because they are
  read on every context load or every turn.
- Write a `description` that says when to read the asset, because the agent
  decides from the header alone.
- Do not write the bundle-context prerequisite in a skill; sync adds it.
- For a skill only the user should start, declare `invocation = "user"` in
  `bundle.toml`.
- For a skill that needs none of its bundle's context, declare
  `context_prerequisite = false` in `bundle.toml`; sync then omits the prerequisite.
- Keep rule ids unique across the installed bundles; a later rule with the same
  id replaces an earlier one.

For a `.md.jinja` source, declare each input under `[variables.<name>]` with a
`type` and, for a local `bundle plan`, a `default`; reference it as
`{{ vars.<name> }}`. Consumers set `[bundles.<bundle>.variables]`.

## Completion

Done when `uv run devkit bundle validate tools/<repo>-devkit/src/<repo>_devkit/bundle`
passes and `uv run devkit sync --check` exits `0`.
