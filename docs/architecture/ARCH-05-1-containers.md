---
id: ARCH-05-1-containers
title: Building Block View - Containers
summary: "Container topology of devkit: workspace packages, the devkit-dist, devkit-agt, devkit-docs, devkit-spec, devkit-advisory and devkit-cli wheels selected through release inventories, the devkit-essential content wheel, and external content packages."
status: active
created_at: 2026-10-17
---

# [ARCH-05-1-containers] Building Block View: Containers

- **arc42**: §5 Building Block View - Level 1 (Containers)
- System context: `ARCH-03-context`. Components: `ARCH-05-2-components`.

---

## 1. Container Topology

devkit is structured as a Python monorepo using `uv` workspaces:

```mermaid
graph TD
    subgraph DevkitWorkspace ["devkit Monorepo (uv workspace)"]
        PkgCore["packages/devkit-core<br>(devkit_core, shared foundation)"]
        PkgCli["packages/devkit-cli<br>(devkit-cli wheel, agent-first CLI boundary)"]
        PkgDist["packages/devkit-dist<br>(devkit-dist wheel, devkit executable)"]
        PkgDevkit["packages/devkit<br>(devkit-agt wheel)"]
        PkgDocs["packages/devkit-docs<br>(devkit-docs wheel, document system)"]
        PkgSpec["packages/devkit-spec<br>(devkit-spec wheel)"]
        PkgAdv["packages/devkit-advisory<br>(devkit-advisory wheel)"]
        PkgAdaptive["packages/devkit-adaptive<br>(devkit-adaptive wheel)"]
        PkgCat["packages/devkit-catalog<br>(devkit-catalog wheel)"]
        PkgEss["packages/devkit-essential<br>(devkit-essential wheel, generic delegation content)"]
        PkgStart["packages/devkit-starter<br>(devkit-starter wheel)"]
        PkgViewer["packages/devkit-viewer<br>(devkit-viewer wheel, internal repository viewer)"]
        PkgDispatch["packages/devkit-dispatch<br>(devkit-dispatch wheel, Codex dispatch plugin)"]
        ModelEmbed["models/devkit-embed<br>(devkit-embed wheel, manual release)"]
    end

    subgraph ConsumerApp ["Consumer Repository (e.g. app-common)"]
        Runtime["Runtime Application Code"]
        DevTools["Development Environment / Agents"]
    end

    PkgAdv -.->|Runtime dependency (std-lib only)| Runtime
    PkgCore -->|Exact actual-version dependency| PkgAdv
    PkgCli -->|Exact actual-version dependency| PkgAdv
    PkgCli -.->|Runtime dependency of click tools| Runtime
    PkgDist -->|Exact actual-version dependency| PkgCli
    PkgDist -->|Exact actual-version dependency| PkgCore
    PkgDist -->|Exact actual-version dependency| PkgAdv
    PkgDevkit -->|Exact actual-version dependency| PkgDist
    PkgDist -.->|Dev dependency (asset distribution only)| DevTools
    PkgDevkit -.->|Dev dependency (CLI harness)| DevTools
    ModelEmbed -.->|Optional search extra| PkgDist
    PkgAdaptive -->|Exact actual-version dependency| PkgDocs
    PkgDocs -->|Harness dependency| PkgDevkit
    PkgDocs -->|Exact actual-version dependency| PkgEss
    PkgCat -->|Exact actual-version dependency| PkgEss
    PkgEss -.->|Generic subagents and orchestration stance| DevTools
    PkgDocs -.->|Document commands and rules| DevTools
    PkgSpec -->|Document dependency| PkgDocs
    PkgSpec -->|Harness dependency| PkgDevkit
    PkgSpec -.->|SDD commands and agent assets| DevTools
    PkgViewer -->|Exact actual-version dependency| PkgDist
    PkgViewer -.->|Optional docs extra| PkgDocs
    PkgViewer -.->|Local read-only viewer| DevTools
    PkgDispatch -->|Exact actual-version dependency| PkgDist
    PkgDispatch -.->|Headless Codex dispatch from the global tool| DevTools
```

---

## 2. Package Breakdown

`devkit-core` owns shared contracts in `devkit_core.base` and implementations in `devkit_core.core`.
Base never imports core. The package depends only on PyYAML and
`devkit-advisory`. Its version follows its shipped payload and exact-pin dependency changes. Generic primitives no longer live
in the dist wheel; project configuration, receipts and CLI support remain there.

Application wheels own independent regular packages: `devkit_dist`, `devkit_agt`, `devkit_docs`,
`devkit_spec` and `devkit_viewer`. `devkit_core` owns the shared foundation and `devkit_cli` the command-line boundary. Only `devkit-advisory`
continues to ship the PEP 420 `devkit.advisory` API; it never ships `devkit/__init__.py`.
No installed file belongs to two wheels. Foundation and application distributions retain unchanged versions and pin workspace runtime dependencies to
their selected actual versions (`ADR-selective-package-versions`, `ARCH-07-deployment`).

### 2.1 `devkit-dist` (`packages/devkit-dist`)
- **Distribution Wheel**: `devkit_dist-<version>-py3-none-any.whl`
- **CLI**: `devkit`, the sole console script: the distribution commands and `devkit host`, plus whatever installed
  packages mount through `devkit.commands` (`ARCH-05-3-command-plugins`).
- **Contents**: Project configuration and receipts (`devkit_dist.features.project`), shared CLI boundary (`devkit_dist.adapters.cli`, `devkit-cli` bound to devkit), document search (`devkit_dist.features.search`), host hooks
  (`devkit_dist.features.host`), asset distribution (`devkit_dist.features.distribution`) with the `.devkit/config.toml` schema and the receipt,
  the root command line (`devkit_dist.cli`, `devkit_dist.__main__`) and the built-in bundles `devkit`, `advisory` and
  `git-commits` (`ADR-package-ownership-and-release-version`).
- **Dependencies**: `click`, `jinja2`, `pyyaml`, `tomlkit`, `devkit-core`, `devkit-cli` and `devkit-advisory` (internal wheels pinned to selected actual versions);
  extra `search` (numpy, tokenizers, `devkit-embed`). It never depends on `devkit-agt`, and its tests also
  run in an environment without it (`just test-dist`).

### 2.2 `devkit-agt` (`packages/devkit`)
- **Distribution Wheel**: `devkit_agt-<version>-py3-none-any.whl`
- **CLI**: no console script; `devkit exec`, `devkit rules`, `devkit workflow`, `devkit gate`, `devkit worktree`,
  `devkit generated`, `devkit integration` and `devkit run` mount under the `devkit` executable through `devkit.commands`
  (`ADR-package-ownership-and-release-version`).
- **Contents**: The developer harness: rules engine, delivery workflows, commit gates, task worktrees, tracked
  generated files, approval-bound integration and the compact runner, with the built-in bundles `authoring` and
  `harness` (auto-selected).
- **Dependencies**: `click`, `pyyaml`, `tomlkit`, `devkit-core`, `devkit-dist` and `devkit-advisory` (internal wheels pinned to their selected actual
  versions); its `search` extra requires `devkit-dist[search]`.

### 2.3 `devkit-advisory` (`packages/devkit-advisory`)
- **Distribution Wheel**: `devkit_advisory-<version>-py3-none-any.whl`
- **Contents**: The Agent Advisory Protocol standard library types (`AdvisoryError`, `Advisory`, `ExitCode`, `Actor`, `Level`, `Retry`).
- **Dependencies**: None (Python standard library only).
- **Role**: Published on its own so consumer libraries can raise and handle advisories without importing the devkit CLI or orchestration engines.

### 2.3.1 `devkit-cli` (`packages/devkit-cli`)
- **Distribution Wheel**: `devkit_cli-<version>-py3-none-any.whl`
- **Contents**: `devkit_cli`, the agent-first output contract of `ARCH-08-1-agent-output` for any click command:
  `Boundary`, the output helpers, `LazyGroup` and the `devkit_cli.testing` helper (`CAP-CLI-agent-cli-toolkit`).
- **Dependencies**: `click` and `devkit-advisory` (selected actual version); nothing else is imported.
- **Role**: The runtime dependency of click tools in other repositories and the base of `devkit_dist.adapters.cli`.
  A semver contract like `devkit-advisory`, advanced when its payload or exact internal pins change.

### 2.4 `devkit-docs` (`packages/devkit-docs`)
- **Distribution Wheel**: `devkit_docs-<version>-py3-none-any.whl`
- **CLI**: `devkit docs`, mounted through `devkit.commands`; its subcommands are cataloged in
  `CAP-HARN-command-mount` §4.2.
- **Contents**: The document system: the document model (kinds, IDs, frontmatter, references, aliases), the
  document index and its memo, namespaces (`[[tool.docs.namespaces]]`), browse and search
  (`devkit_docs.features.documents`); the implementations of the document rules and the entrypoint path
  contract (`devkit_docs.features.governance`); the `DOCS_` codes and the proposal layout and effort vocabulary (`devkit_docs.base`).
  It registers the auto-selected `docs` bundle with its default `core` preset, document instructions and document
  rule assets. It knows no delivery process: the `devkit.docs.status_overlay` entry-point group lets a delivery
  package change how `devkit docs list` shows a document's status, `devkit.docs.active_work` supplies the work under
  way per document and `devkit.docs.blockers` what holds an area's documents up (the `blockers` option of the area
  rollup use case `AreaRollupUseCase`).
- **Dependencies**: `devkit-agt`, `devkit-essential`, `devkit-dist`, `devkit-advisory`, `devkit-core` and `click` (internal wheels pinned to selected actual
  versions); its `search` extra requires `devkit-agt[search]`. It never imports `devkit_spec` (`ADR-document-system`).
- **Contracts**: `CAP-DOCS-document-model`, `CAP-DOCS-docs-bundle`.

### 2.5 `devkit-spec` (`packages/devkit-spec`)
- **Distribution Wheel**: `devkit_spec-<version>-py3-none-any.whl`
- **CLI**: `devkit spec` (`new`, `proposal`, `policy`, `entrypoints`, `scope`, `worker`, `wave`), mounted through
  `devkit.commands`.
- **Contents**: Proposals, spec bundles, delivery integration, code entrypoints (derive and apply), scope registry,
  delivery policy, worker inspection, the lifecycle rules, and the `spec` guidance bundle with its workflows,
  rules, templates and opt-in docs skeleton. The `spec` bundle ships lifecycle rule assets; the `docs` bundle
  ships document rule assets whose wrappers import `devkit_docs`. `devkit-spec` registers the `spec` status overlay
  that shows a draft proposal under Planning as `reviewing`.
- **Dependencies**: `devkit-docs`, `devkit-agt`, `devkit-dist`, `devkit-advisory`, `devkit-core` and `click` (internal wheels pinned to selected
  actual versions); its `search` extra requires `devkit-docs[search]`. Its proposal acceptance and handoff run through the `devkit spec proposal` CLI,
  and the base harness remains SDD-agnostic (`ADR-document-system`).
- **Generic first**: a generic capability that devkit-spec needs MUST be added to the base packages
  (`devkit-core`, `devkit-dist`, `devkit-agt` or `devkit-docs`) first; devkit-spec keeps only spec-driven behavior.
  `RULE-architecture` keeps the base packages from importing `devkit_spec`; the placement itself is review only.
- **Contracts**: `CAP-HARN-command-mount`, `CAP-HARN-agent-guidance`.

### 2.6 `devkit-viewer` (`packages/devkit-viewer`)
- **Distribution Wheel**: `devkit_viewer-<version>-py3-none-any.whl`, carrying the committed page build.
- **CLI**: `devkit viewer serve`, mounted through `devkit.commands`: a foreground, loopback-only, read-only server
  for several local repositories.
- **Contents**: the server (`devkit_viewer`) and, under `frontend/`, one Svelte Vite application whose build is
  committed under `src/devkit_viewer/static/`. It is an internal tool with no published or vendored library. Node is
  needed only to change the frontend.
- **Dependencies**: `devkit-core`, `devkit-dist`, `devkit-advisory` and `click`, each direct. It
  consumes foundation primitives, distribution project support and `devkit.advisory`. The optional extra `docs`
  (`devkit-viewer[docs]`) adds `devkit-docs`, pinned to its exact version and imported only by the area endpoints for
  the area status; installing it brings `devkit-agt` with `devkit-docs`, the base wheel does not. The viewer uses the
  `devkit-docs` area rollup for the area status and no `devkit-spec` code; the page parses every other document
  itself.
- **Contracts**: `CAP-VIEW-repository-viewer`, `ADR-internal-repository-viewer`, `ADR-viewer-without-harness-dependency`,
  `ADR-viewer-area-status-data-path`.

### 2.7 `devkit-dispatch` (`packages/devkit-dispatch`)
- **Distribution Wheel**: `devkit_dispatch-<version>-py3-none-any.whl`.
- **CLI**: `devkit codex run|resume|status|fingerprint`, mounted through `devkit.commands`: a headless runner for the
  Codex CLI, meant for use outside a project from the user's global devkit tool.
- **Contents**: the `codex` feature (`devkit_dispatch.features.codex`) and the user-invoked `orchestrate-codex`
  bundle, an Antigravity-only, globally eligible skill that calls `devkit codex` through the global tool's executable.
- **Dependencies**: `devkit-core`, `devkit-cli`, `devkit-advisory`, `devkit-dist` and `click`, each direct and the
  internal wheels at exact pins; it never imports `devkit_agt`. The `tool` release closure installs it with
  `devkit-dist` (`ARCH-07-deployment`).
- **Contracts**: `CAP-DLV-codex-dispatch`, `ADR-global-tool-dispatch-invocation`.

### 2.8 Content, Opt-in and Example Packages
- **`devkit-adaptive` (`packages/devkit-adaptive`)**: Owns the opt-in `adaptive-dev` kernel bundle and the `devkit adaptive` extensions, plan, boundary and context commands. It requires `devkit-docs`, `devkit-dist`, `devkit-advisory`, `devkit-core` and `click` (internal wheels pinned to selected actual versions), and never imports `devkit_spec`.
- **`devkit-essential` (`packages/devkit-essential`)**: Content-only wheel with no runtime dependency. It owns the auto-selected `essential` bundle: the default `subagents` preset carries the generic `role-worker`, `scout`, `reviewer`, `implementer` and `moonshot` subagents and the orchestration stance document, and the opt-in `skills` preset the user-invoked `orchestrate`, `decision-brief`, `code-sweep`, `review-triage` and `polish-skill` skills (`CAP-DIST-essential-bundle`, `ADR-essential-delegation-package`). devkit-docs and devkit-catalog require it at an exact pin; devkit-spec and devkit-adaptive get it through devkit-docs.
- **`devkit-catalog` (`packages/devkit-catalog`)**: Ships opt-in bundle assets that are installed in the environment but only deployed when explicitly selected (`devkit add <bundle>`). It requires `devkit-essential` at an exact pin and nothing else.
- **`devkit-starter` (`packages/devkit-starter`)**: Example external content package demonstrating bundle authoring.
- devkit-essential, devkit-catalog and devkit-starter test their bundles against the manifest reader of `devkit-dist`, a development dependency only.
- **`devkit-embed` (`models/devkit-embed`)**: Hand-built data package containing the default dense embedding model for the `search` extra of `devkit-dist` (and `devkit-agt[search]`).

### Repository development bundle

`tools/devkit-dev` owns repository-specific project structure and layering checks and the release handbook
playbook (`handbook` preset; `CAP-DLV-release-handbook`), whose script lives in root `scripts/handbook.py`. It is a
bundle-only development package; optional `base`, `utils` or feature layers may be added when it
acquires Python behavior. Its rules and playbook are separate from the reusable assets shipped to consumers.
