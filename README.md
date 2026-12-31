# devkit

devkit is a **host-agnostic development harness** for AI coding agents. It gives teams a common
way to share project guidance, coordinate work and verify changes across agent hosts such as
Codex and Claude Code. Each host runs the agent loop and manages its sessions.

This personal developer tools monorepo ships the `devkit` CLI in two distributions released together.
`devkit-dist` provides the executable, bundles, native projections, sync, context loading, playbooks
and native hooks. `devkit-agt` adds repository rules, delivery workflows, commit gates, task worktrees
and compact command output. `devkit-advisory` provides agent advisories.

![Developers and coding agents use the devkit CLI to sync project guidance and manage Git worktrees and gates.](docs/system/architecture/assets/devkit-overview.svg)

See the [architecture overview](docs/system/architecture/LOCAL.md) for the package map and runtime sequences.

## Installing with an AI agent

Give your coding agent the installation guide and let it take over:

```text
Install devkit in this repository by following
https://github.com/mjkimR/devkit/blob/main/guides/INSTALL_GUIDE.md
```

The agent checks whether the repository is new or existing, analyzes it, proposes a plan and recommended bundles,
and asks before writing anything or committing. Before upgrading an existing installation, check the
[migration guide](guides/MIGRATION.md) for actions that apply to your setup.

## Structure

Workspace units live under role-based roots; `ARCH-05-1-containers` owns each layer's role, units and checked
dependency boundary.

### Foundation and runtime libraries

[`libs/devkit-advisory`](libs/devkit-advisory/), [`libs/devkit-cli`](libs/devkit-cli/),
[`libs/devkit-core`](libs/devkit-core/)

### Platform and delivery

[`packages/devkit-dist`](packages/devkit-dist/), [`packages/devkit-agt`](packages/devkit-agt/),
[`packages/devkit-docs`](packages/devkit-docs/), [`packages/devkit-development`](packages/devkit-development/)

### Content bundles

[`bundles/devkit-essential`](bundles/devkit-essential/), [`bundles/devkit-catalog`](bundles/devkit-catalog/),
[`bundles/devkit-starter`](bundles/devkit-starter/)

### Optional CLI extensions

[`extensions/devkit-dispatch`](extensions/devkit-dispatch/), [`extensions/devkit-viewer`](extensions/devkit-viewer/)

### Repository tooling

[`tools/devkit-dev`](tools/devkit-dev/)

### Model and examples

[`models/devkit-embed`](models/devkit-embed/), [`examples/bundles/`](examples/bundles/)

### Other directories

`scripts/` holds the shell logic behind the justfile recipes, `guides/` the agent-facing installation guides and,
under `guides/bundles/`, human bundle usage guides, and `docs/` the Living Spec documentation.

Application packages place behavior in `features/<feature>/`, with transport adapters, use cases,
services, repositories and models added as needed. Shared contracts and technical helpers belong in
optional `base/` and `utils/`; `devkit_core` uses `base/` and `core/` for the shared foundation.
Application-owned content lives in each package's `src/<import>/bundles/<name>/bundle/`, including single-bundle
packages.
Content packages and `tools/devkit-dev` can remain bundle-only. Package initializers manage exports,
imports and loading; business logic lives in named modules. See `ARCH-05-2-components` for dependencies.

Package tests use `tests/unit/`, `tests/integration/` and `tests/e2e/` as needed, mirroring source
ownership within each tier, with helpers in `tests/support/`. Rule tests stay beside their rules.
The repository's wheel-installation consumer smoke is cross-package e2e coverage; see
[CI/CD](docs/reference/development/ci-cd.md#2-test-execution-and-restricted-environments).

## Development

Supported platforms: macOS and Linux only (POSIX). Python 3.12+, `uv`, and `just` are required (`git` too for `just smoke`).

```bash
just init                  # create the virtualenv with every workspace package and the released model wheel
just lint                  # ruff fix + format (just lint-check verifies only, as CI does)
just check                 # pyright
just test                  # pytest; just test-cov adds coverage
just test-dist             # the devkit-dist tests in a separate environment without devkit-agt
just test devkit gate      # one module's areas or paths
just test-affected         # the tests the changes since main can affect (--tier e2e or all widens the default unit-integration)
just test-e2e              # one module's e2e tests, or all (just test-e2e [module] [area|path...])
just rules-check           # devkit rules check on the working tree
just rules-check --staged  # the exact staged tree
just rules-check --ci --base origin/main
just smoke                 # build the wheels and exercise them from a fresh consumer project
just --list                # every recipe (rules-fix, rules-phases, rules-explain, workflow, gate, ...)
```

Module commands accept `all`, a project name from the `[project]` table in a workspace member's `pyproject.toml`,
or a short name. For example, `just test dev` selects `devkit-dev`. In [scripts/_lib.sh](scripts/_lib.sh),
`list_modules` discovers projects under the workspace member roots and `module_short_names` lists their aliases.
An unknown name prints both lists.

Feature names select their tests across tiers and matching source subtrees; tier names (`unit`, `integration`, `e2e`) or explicit paths also narrow `test` and `test-cov`, and extra pytest arguments follow them: `just test devkit gate worktree -k cache`. `just test-affected [--base REF] [--list] [--tier unit-integration|e2e|all] [-- PYTEST-ARGS]` derives the paths from the changes since the merge base with `main`.

This repository's lint, type-check and test recipes use `devkit run` for bounded output.
When changing or repairing the runner, use `DEVKIT_RUN_MODE=raw just test` (also supported by
the lint, check and coverage recipes) to run tools directly. CI runs the full checks in raw mode
and separately runs the compact tests through `devkit run`.

`uv run pytest` from the repository root runs every test.

The optional `devkit-development` distribution owns both `devkit_spec` and `devkit_adaptive`.
The Python packages include `devkit_dist`, `devkit_agt`, `devkit_core`, `devkit_cli`, `devkit_docs`, `devkit_spec`, `devkit_adaptive`,
`devkit_essential`, `devkit_viewer` and `devkit_dispatch`. The runtime advisory library preserves `devkit.advisory`. The distributions are
`devkit-dist` and `devkit-agt` to avoid confusion with the unrelated `devkit` project on PyPI.
They are not published to PyPI; install them from Git or an explicit wheel URL/path.

## Using devkit in another project

No package index hosts these wheels. Each `vX.Y.Z` tag publishes a GitHub Release
with changed wheels, `SHA256SUMS`, a complete `release-inventory.json` and install commands. Unchanged wheels retain their original URLs; install the inventory-selected closure:

```bash
# Read each URL from the chosen release-inventory.json or copy its generated release-note command.
uv add --dev "devkit-agt @ <devkit-agt-inventory-wheel-url>" \
  "devkit-dist @ <devkit-dist-inventory-wheel-url>" \
  "devkit-core @ <devkit-core-inventory-wheel-url>" \
  "devkit-cli @ <devkit-cli-inventory-wheel-url>" \
  "devkit-advisory @ <devkit-advisory-inventory-wheel-url>"
# or, with dense and hybrid search (numpy, tokenizers and the 15 MB embedding model):
uv add --dev "devkit-agt[search] @ <devkit-agt-inventory-wheel-url>" \
  "devkit-dist[search] @ <devkit-dist-inventory-wheel-url>" \
  "devkit-core @ <devkit-core-inventory-wheel-url>" \
  "devkit-cli @ <devkit-cli-inventory-wheel-url>" \
  "devkit-advisory @ <devkit-advisory-inventory-wheel-url>" \
  "devkit-embed @ <devkit-embed-inventory-wheel-url>"

uv run devkit sync          # deploys auto-selected bundles (built in: devkit, advisory, harness)
uv run devkit add git-commits authoring   # opt-in practice bundles built into devkit
uv run devkit status --bundles
uv run devkit rules check
```

`devkit-agt` requires `devkit-dist`, `devkit-core`, `devkit-cli` and `devkit-advisory` at their actual inventory-selected versions, and no index
serves them, so all five wheels are named. A repository that only deploys agent assets installs `devkit-dist` (with
`devkit-core`, `devkit-cli` and `devkit-advisory`) alone: it gets sync, context loading, playbooks and native hooks, the `devkit` and `advisory`
bundles, and no harness command or guidance (`devkit rules` and the other harness commands answer with
`HARNESS_COMMAND_UNAVAILABLE`). A Git installation declares exactly one of the two, never both (`devkit-agt` brings
`devkit-dist` from the same commit); a release-wheel installation of `devkit-agt` names the `devkit-dist`, `devkit-core`, `devkit-cli`
and `devkit-advisory` wheels next to it only because no index serves them. A library or service that only raises
and renders advisories at runtime depends on `devkit-advisory` alone (standard library only, no CLI, no bundles);
its development tooling adds `devkit-dist` or `devkit-agt`. A click tool that agents run depends at runtime on
`devkit-cli` (with `devkit-advisory`) for devkit's output contract, and its repository can select the opt-in `cli-tool`
bundle of `devkit-catalog` for the structure guide and rules. The import remains `devkit.advisory`; only the advisory wheel contributes to the `devkit` namespace. A tool installation names the owner of the `devkit` executable
and adds the harness: `uv tool install <devkit-dist requirement> --with <devkit-agt requirement>`. The release
`tool` installation also adds `devkit-essential` and `devkit-dispatch`, so the global tool serves `devkit codex` and
offers the `essential` and `orchestrate-codex` bundles to `devkit add --global`.

A wheel built here works the same way by path
(`uv build --all-packages --wheel --out-dir dist`). Installing from Git
(`[tool.uv.sources]` with `subdirectory = "packages/devkit-agt"`, or `packages/devkit-dist`) brings
`devkit-dist`, `devkit-core`, `devkit-cli` and `devkit-advisory` from the same commit and, with the `search` extra, the model
wheel from the release `packages/devkit-dist/pyproject.toml` pins: uv applies a Git
dependency's own sources. Declare none of them again with another source, or uv
reports conflicting URLs. The example content
package `devkit-starter` is in each release too: add its wheel the same way, then
`uv run devkit add starter`. So is `devkit-catalog`, whose opt-in bundles deploy
only after `uv run devkit add <bundle>`; like `devkit-docs`, it requires `devkit-essential`, whose auto-selected
`essential` bundle deploys the generic subagents on the next sync.
So is `devkit-viewer`, which mounts `devkit viewer serve`.

```bash
uv add --dev "devkit-agt @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-agt"
# or distribution only:
uv add --dev "devkit-dist @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-dist"
```

For SDD and Adaptive together, install [devkit-development](packages/devkit-development/README.md)
and run `uv run devkit add development`. Either `/spec` or `/adaptive-dev` can then start a task under
either project default. For documents alone, install `devkit-docs`. If a project already uses either
standalone distribution, [rehearse the upgrade](guides/install/paired-development.md) first.

Native skill and subagent copies go to Codex, Claude Code and Antigravity by
default; narrow them with `devkit sync --agent codex` (repeatable). To try a sync
without a consumer project, point `-w` at an existing empty directory:
`uv run --package devkit-agt devkit sync -w /tmp/my-project`.

## Releasing

Edit root `VERSION` (for example, `0.2.1`), download the last completed release's inventory as the baseline, then
prepare and check the metadata:

```bash
gh release download v0.2.0 -p release-inventory.json --dir dist/baseline
just version-sync --baseline dist/baseline/release-inventory.json
just version-check --baseline dist/baseline/release-inventory.json
```

Run lint, type checks and `just test-affected`, commit the release metadata, then tag that commit `v0.2.1` and push
the tag. The release workflow (`.github/workflows/release.yml`) builds and publishes. `just release-build` reads the
plan committed in the tag and requires HEAD to be the tagged commit, so it fails before the tag exists; run
`just release-build v0.2.1 --baseline dist/baseline/release-inventory.json` only to rebuild an existing tag locally,
with that tag checked out.

A release that a decision record declares a coordinated baseline adds `--coordinated` to `just version-sync` only;
0.2.0 was prepared that way against the v0.1.7 inventory (`ADR-coordinated-0-2-0-baseline`). A repository without
any completed inventory first imports one completed lockstep release's original wheels and SHA256SUMS explicitly:

```bash
uv run python scripts/version.py --bootstrap v0.1.6 --source v0.1.6 \
  --artifacts dist/original-v0.1.6 --output dist/baseline/baseline-v0.1.6.json --repository mjkimR/devkit
```

These paths and tags illustrate inputs; they do not assert that historical assets are available. Missing or corrupt
originals block bootstrap. Commit `VERSION`, generated package metadata, `uv.lock`, sync receipt and `scripts/releases/pending.json` together;
the baseline file stays uncommitted. Outside a coordinated baseline, only changed distributions and exact-pin reverse
dependents take the release version; unchanged packages and bundles retain their versions. Repeated preparation compares with the same
completed baseline and logically unwinds recorded generated edits. Lock or sync failure leaves an incomplete plan
and no success sentinel. Resolve the failure and rerun the same command. For the next release, pass that release's completed inventory;
tooling verifies and supersedes its retained committed plan without unwinding published metadata. An older baseline
that disagrees with current package versions refuses. Metadata edited during comparison is preserved and preparation
refuses before generated writes; rerun after editing finishes.

After the metadata reaches `main`, the maintainer authorizes the matching tag. CI verifies main ancestry and the
committed complete plan, builds changed publication wheels, verifies reused originals, then publishes a completed
inventory last. Retry reuses matching uploaded bytes and uploads missing assets only; a mismatch refuses. No wheel
identity is rebuilt and republished. `ARCH-07-deployment` and `ADR-selective-package-versions` own the contract.
The executable version remains installed `devkit-dist`; static package metadata supports standalone Git builds.

To refresh the handbook for this release, run the `devkit-dev/handbook` playbook after editing `VERSION` and before
the metadata commit; only a release whose tag equals `handbook/manifest.json`'s tag checks the handbook
before it builds, through the script behind `just handbook release-check <tag>`.

Synchronization also runs `uv run --no-active devkit sync` after locking to refresh deployed bundles and
`.devkit/installation.json`. Commit the refreshed receipt with the release metadata. A sync failure stops release
preparation without a success sentinel; resolve its advisory and rerun `just version-sync --baseline FILE`.

`devkit-embed` keeps its own version too and is not rebuilt by releases: devkit
installs it, in this workspace and from Git, from the committed wheel in
`models/devkit-embed/wheels/` pinned in `[tool.uv.sources]`. When the model changes,
bump its version in `models/devkit-embed/pyproject.toml` and the `devkit-dist[search]`
requirement on it, run `just model-build` (fetches and verifies the files, builds
`dist/model/`), copy the built wheel into `models/devkit-embed/wheels/`, and run `uv lock`.

## Documentation

- `ARCH-01-introduction-and-goals`: modules, interaction model, and the full documentation index.
- `ARCH-05-1-containers`: the layer taxonomy, each package's role and its dependency boundary.
- [Module References](docs/reference/development/reference/README.md): CLI/API quick references per module.
- Handbook for people: a release snapshot of the Living Spec in English and Korean under `handbook/en/` and
  `handbook/ko/`, written when a release preparation refreshes it on request; each page names the release it
  describes, and `docs/` prevails on any conflict (`CAP-DLV-release-handbook`).

Package READMEs, grouped by layer:

- **Foundation and runtime libraries**
  - [devkit-advisory](libs/devkit-advisory/README.md): the `devkit.advisory` library for other repositories' runtime.
  - [devkit-cli](libs/devkit-cli/README.md): the agent-first command-line boundary for click tools.
  - [devkit-core](libs/devkit-core/README.md): the shared `devkit_core` foundation.
- **Platform and delivery**
  - [devkit-dist](packages/devkit-dist/README.md) and [devkit-agt](packages/devkit-agt/README.md): the
    distribution engine and the developer harness; their module references are linked from the reference index.
  - [devkit-docs](packages/devkit-docs/README.md): the document system (`devkit docs`, the document model and the
    document rules).
  - [devkit-development](packages/devkit-development/README.md) supplies Spec-Driven Development (SDD) and
    Adaptive commands and the optional `development` bundle.
- **Content bundles**
  - [devkit-essential](bundles/devkit-essential/README.md): the generic subagents, the orchestration stance and the
    opt-in explicit skills of the `essential` bundle.
  - [devkit-catalog](bundles/devkit-catalog/README.md): opt-in content bundles and how to add one.
  - [devkit-starter](bundles/devkit-starter/README.md): an example content package.
- **Optional CLI extensions**
  - [devkit-dispatch](extensions/devkit-dispatch/README.md): the `devkit codex` command plugin and the
    `orchestrate-codex` bundle.
  - [devkit-viewer](extensions/devkit-viewer/README.md): the local repository viewer and its frontend commands
    (`just viewer ...`).
- **Repository tooling**
  - [devkit-dev](tools/devkit-dev/README.md): the repository development bundle and its structure rules.
- **Model and examples**
  - [devkit-embed](models/devkit-embed/README.md): the embedding model of the `search` extra, built by hand.
  - [delivery-workflow bundle](examples/bundles/delivery-workflow/README.md): an example bundle.
