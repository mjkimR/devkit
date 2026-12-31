---
id: ARCH-05-2-components
title: Building Block View - Components
summary: "Application feature layers, package initialization and bundle ownership conventions, dependency relationships, and unit/integration/e2e test boundaries across the devkit workspace."
status: active
created_at: 2026-10-17
---

# [ARCH-05-2-components] Building Block View: Components

- **arc42**: §5 Building Block View - Level 2 (Components)
- Containers: `ARCH-05-1-containers`. Runtime: `ARCH-06-runtime-view`.

---

## 1. Subsystem Decomposition & Layering

Each application wheel owns a regular Python package (`ARCH-05-1-containers`): `devkit_dist`
holds distribution behavior and the root command line; `devkit_agt` holds the harness engines;
`devkit_docs` holds the document system; `devkit_spec`, `devkit_adaptive`, `devkit_viewer` and `devkit_dispatch` own
their extensions.
The public advisory API remains `devkit.advisory`. `ADR-package-ownership-and-release-version` records the ownership and
layout decision; `ADR-document-system` places the document layer in `devkit_docs` below `devkit_spec`.

![The root CLI discovers six command providers. Spec and adaptive share the document system, which depends on the harness.](assets/devkit-components.svg)

Arrows point from a consumer to the subsystem it uses. The map shows selected dependencies.
The root CLI discovers installed providers through `devkit.commands`. The document system calls spec providers
through `devkit.docs.status_overlay`, `devkit.docs.active_work` and `devkit.docs.blockers`.
The viewer loads the optional `docs` extra for area status.

### 1.1 Package Layout

`[tool.uv.workspace] members` in the root `pyproject.toml` declares the member roots: `libs/`, `packages/`,
`bundles/`, `extensions/` and `tools/` (`ADR-workspace-root-taxonomy`). Each unit's sources live in
`<root>/<unit>/src/` and its tests in `<root>/<unit>/tests/{unit,integration,e2e}/`; the repository's development
tooling stays in `tools/devkit-dev`.

`RULE-architecture` derives its orphan-source scan from those members patterns and reports a pattern that matches no
member directory (none holds a `pyproject.toml`). It also enforces the declared-requirement root boundaries of
`ADR-workspace-root-taxonomy` over each member's `[project]` `dependencies` and `optional-dependencies` (not
`[dependency-groups]` or imports); the root taxonomy itself is owned by `ARCH-05-1-containers`:

| Member root | Its requirements MAY reach |
| --- | --- |
| `libs/` | `libs/` |
| `packages/` | `libs/`, `packages/`, `bundles/`, `models/` |
| `bundles/` | `bundles/` |
| `extensions/` | any root (unchecked) |
| `tools/` | any root except `extensions/` |

A member outside `extensions/` MUST NOT require an `extensions/` member. A requirement maps to the root of the member
that provides it or, for a non-member, of its `[tool.uv.sources]` `path`; third-party names are not checked.

Application behavior lives under `features/<feature>/`. A feature adds only the layers it needs:

```text
<package>/
├── base/                     # optional contracts shared by features
├── utils/                    # optional technical helpers
├── bundles/<name>/bundle/    # application-owned content, when present
└── features/<feature>/
    ├── cli/                  # command adapters
    ├── http/                 # HTTP request adapters
    ├── usecases/             # operations exposed by adapters
    ├── services/             # domain policy and reusable operations
    ├── repositories/         # filesystem, Git and other external IO
    └── models/               # feature-owned values and contracts
```

A small layer may be a single module instead of a directory. Do not create empty layers,
package-level `core/`, or a layer solely to forward a call. `base/` and
`utils/` are optional. The foundation package is the explicit exception: `devkit_core.base` holds
shared contracts and errors, and `devkit_core.core` holds generic implementations.
A package may explicitly declare shared transport adapters: dist owns `adapters/cli.py` for
its common CLI boundary, and docs and spec each own `adapters/cli.py` for the sentinel output their commands share, with the `--task-context` option in spec. docs also owns `adapters/pytest_plugin.py`, the pytest transport of its `evidence` feature, beside `adapters/cli.py`. These adapters remain above application layers and call use cases. Application-owned bundles live under
`bundles/<name>/bundle/`, including a package with only one bundle. Content-only packages
may retain their existing bundle-only layouts. The content-only `devkit_essential` owns the auto-selected `essential`
bundle under `devkit_essential/bundles/essential/bundle/`: its default `subagents` preset carries the generic
`role-worker`, `scout`, `reviewer`, `implementer` and `moonshot-designer` subagents and the bundle-root `orchestration.md`
and `moonshot.md` documents, and its opt-in `skills` preset carries the user-invoked `kit-orchestrate`, `kit-moonshot`, `kit-decision-brief`, `kit-code-sweep`,
`kit-review-triage`, `kit-polish-skill`, `kit-retro`, `kit-product-review`, `kit-skillify`, `kit-knowledge` and `kit-docs-enrich` skills, with no runtime dependency or feature layer
(`CAP-DIST-essential-bundle`). The `kit-moonshot` skill carries the design guidance in `references/core.md` and the
delegation stance in `orchestration.md` with its links resolved under the skill's own `orchestration/` directory.
The content-only catalog owns the opt-in `deep-research` bundle under
`devkit_catalog/deep_research/bundle/` and the `app-uiux-improve`, `design-explore` and `pilot-debrief` bundles below.
The optional `devkit-development` distribution owns both regular packages and the explicitly selected `development` bundle.
`devkit_adaptive` implements the `extensions`, `plan`, `boundary` and `context` features.
Its feature edges are `extensions` → `devkit_dist.features.project`; `boundary` and `context` → `extensions` and
`devkit_dist.features.project`; and `plan` → `extensions`, `boundary`, `devkit_dist.features.project` and
`devkit_docs.features.documents`, which it reaches only through the public entrypoint-owner use case
`devkit_docs.features.documents.usecases.owners`, the `DocumentIndex` the feature package root exports and the
document-path predicates of the public module `devkit_docs.features.documents.repositories.index`. Its public
modules are the extensions resolver `devkit_adaptive.features.extensions.usecases.resolve` (the public read use case),
the extension model `devkit_adaptive.features.extensions.models.schema`, the work tree lookup
`devkit_adaptive.features.extensions.repositories.worktree`,
`devkit_adaptive.features.boundary.usecases.changes` and `devkit_adaptive.features.context.models.headings`. Both
`devkit_spec` and `devkit_adaptive` sit above devkit-docs and neither imports the other. The viewer's `browse` feature reaches devkit-docs only through the public module `devkit_docs.features.evidence.usecases.area` (feature edge `devkit_docs.features.evidence`), imported lazily under its optional `docs` extra (`ADR-viewer-area-status-data-path`). The adaptive entry, kernel role overlays and context
template remain independent of `deep-research`; neither bundle shares an asset with the other. The opt-in `app-uiux-improve` content bundle lives under
`devkit_catalog/app_uiux_improve/bundle/`; its user-invoked entry and local design roles add no runtime dependency or
shared orchestration module, Impeccable stays an optional external skill the user installs or asks the coordinator to
install, and its human usage guide lives outside the bundle under `guides/bundles/`
(`CAP-DLV-uiux-improvement`). The opt-in `design-explore` bundle lives under
`devkit_catalog/design_explore/bundle/`; its user-invoked skill, local solution-explorer/researcher/critic roles
and references are content only, with no runtime dependency, shared orchestration module or companion asset import
(`CAP-DLV-design-exploration`). The opt-in `pilot-debrief` bundle lives under `devkit_catalog/pilot_debrief/bundle/`; its
user-invoked skill and start-mode reference are content only, with no roles, subagents or runtime dependency
(`CAP-DLV-pilot-debrief`). `CAP-DLV-adaptive-development` and `CAP-DLV-deep-research` own the agent behavior. `tools/devkit-dev` owns the repository's
structure and layering rules and the release handbook playbook (`CAP-DLV-release-handbook`) in a development bundle;
its initial layout is bundle-only.

Package initializers own package management: explicit exports, import control, lazy loading and
dynamic discovery are allowed in `__init__.py`. Business operations, domain validation and command
handlers belong in named modules. A CLI directory can split related command groups into separate
modules and assemble its Click group in `app.py`; there is no one-command-per-file requirement.

CLI- and HTTP-exposed application operations implement `devkit_core.base.usecase.BaseUseCase` with a
fully typed `execute` method. Each operation keeps its existing arguments and result type; a request DTO
is not mandatory. Constructors receive dependencies and retain shared engines without executing domain
operations. Internal composition and helper functions remain functions. Synchronous and asynchronous
implementations use the same identification contract. The base does not add authorization, transactions,
retries or logging, and cannot replace runtime policy checks.

`RULE-usecase-boundaries` checks these exposed boundaries without importing application code. It complements
import-direction checks: a directory name alone does not identify an executable operation. Explicit
transport bootstrap and infrastructure helpers are declared narrowly rather than exempting feature modules.
A feature introduces repository `Protocol` contracts when implementations need substitution; there is no
required `BaseRepository`, Command registry or Unit of Work. CLI commands remain transport adapters.

### 1.2 Layering Rules

- CLI and HTTP adapters invoke use cases. They own transport parsing and output shaping.
- Use cases coordinate feature operations through services, repositories and models.
- Services and repositories may use models, base contracts and technical helpers; they never import
  use cases or transport adapters. Models do not import services, repositories or higher layers and do not read files,
  discover directories or launch Git. Repositories own these external operations.
- Package `base` contracts do not import feature implementations or `utils`; technical helpers do not
  import features. `devkit_core.base` never imports `devkit_core.core` or an application package.
- Feature dependencies follow the package's declared acyclic graph. Shared project configuration
  and receipts belong to the distribution's project feature. Its models hold receipt, template and
  presentation contracts; repositories read configuration and receipts; services resolve configured
  presentation; use cases coordinate CLI invocation. Cross-package imports target the owner's independent namespace.
- `devkit_dist` never imports `devkit_agt`, including dynamic module paths
  and entry-point targets. Its tests run with `devkit-agt` absent (`just test-dist`).
- Entry-point groups preserve dependency inversion: `devkit.commands`, `devkit.post_sync`, `devkit.post_sync_preview`,
  `devkit.config_tables`, `devkit.config_template`, `devkit.context_documents`,
  `devkit.hygiene`, `devkit.docs.status_overlay`, `devkit.docs.active_work` and `devkit.docs.blockers` retain their
  public names; the
  `devkit.finish_guard` group is retired (`ADR-single-local-landing-route`). Their targets use the owning package namespace.
  pytest's external `pytest11` group is registered by `devkit-docs` alone, for its `devkit-contract` plugin
  (`ADR-contract-marker-plugin`); `devkit-dist` configuration names no `devkit_docs` module.
- Bundle rule code is content loaded by the rule engine. It uses public foundation and rule APIs;
  bundle modules do not become a shortcut around application layer boundaries.

Proposal handoff and optional scope registration are coordinated by the delivery feature.
The public `devkit_docs.features.documents.services.workspace` module classifies anchors from a single
tree and checks direct completion evidence. The SDD delivery feature uses proposal adoption and handoff
preflight. The workflow engine enforces generic field exclusions independently of document readers.

The proposal CLI group calls the delivery acceptance and handoff use cases;
proposal state operations remain in the proposals feature. Shared branch conventions and
Git branch queries belong to the policy feature, keeping proposal state independent of delivery
orchestration. `devkit_docs.features.documents` owns the document kind definitions, including the delivery
kinds and the first-class design/domain/operations definitions, that every `devkit_spec` feature reads; `devkit_docs.features.governance` owns the document rules'
implementations, and `devkit_spec.features.governance` the lifecycle rules. `devkit_docs` MUST NOT import
`devkit_spec`; a delivery-specific status reaches `devkit docs list` only through the
`devkit.docs.status_overlay` entry-point group, and delivery work reaches `devkit docs show`,
`devkit docs list --active-work` and the area rollup use case's `active_work` option only through the
`devkit.docs.active_work` entry-point group, and blockers reach the area rollup use case's `blockers` option only
through the `devkit.docs.blockers` entry-point group; both providers
live in `devkit_spec.features.scope` (`RULE-architecture` over `.devkit/architecture.toml`).
The `devkit_docs` features stay workflow-neutral: document structure, the Living Spec status schema, rule marker
parsing, factual lookup and the overlays those three entry-point groups supply, with no coverage or drift gate. Consumer
guidance absorbs documentation drift without blocking: the Adaptive Host activates or removes planned direction
when work is integrated or dropped, and the `spec` milestone completion review, the planned inventory of the
`devkit_spec.features.governance` hygiene extension, the non-blocking stale-trace notice of the
`devkit_docs.features.governance` hygiene extension (`CAP-DOCS-document-model#stale-trace-notice`) and the
user-invoked `kit-code-sweep` skill of the opt-in `essential:skills` preset
(`CAP-DLV-maintenance-sweep`) report stale planned direction as notices or findings (`CAP-HARN-agent-guidance`).

Repository structure rules check folder conventions, layer direction and explicit per-feature
dependencies, including actual feature cycles. Package tests cover package ownership;
independent-wheel tests cover import isolation.

### 1.3 Test Layout

Each package uses only the test tiers it needs under `<root>/<unit>/tests/`, with source ownership mirrored below the
tier:

```text
<root>/<unit>/tests/
├── unit/
│   ├── base/
│   └── features/<feature>/
├── integration/
│   ├── features/<feature>/
│   └── bundles/
├── e2e/
├── support/
└── conftest.py
```

Unit tests isolate a behavior or contract; CLI parsing and output with a substituted use case can
be unit tests. Integration tests connect real components or exercise filesystem, Git, provider
discovery and other external boundaries. E2e tests exercise the installed product through public
CLI entry points. These distinctions depend on the exercised boundary, not whether the
package is an application or a library. Foundation tests mirror `base/` and `core/` instead of
features. Content-package tests use the same tiers around bundle loading and validation.

Rule tests remain in `<rule>/tests/` so they deploy and run with the rule. Package helpers belong
in the owning package's `tests/support/`. Keep fixtures at the narrowest useful `conftest.py` scope.

Concrete test utilities reused across packages may live in `devkit_dev.testing`.
The development tool declares `testing` in its `root_modules` in `.devkit/architecture.toml`.
Only tests import `devkit_dev.testing.FakeClock`. Core deadline tests and scope collection tests
share this clock under `ADR-shared-test-clock`. Product runtimes MUST NOT depend on the development tool.

Repository-owned consumer smoke scripts build and install wheels in fresh environments and cover
cross-package e2e combinations. Individual packages need no duplicate installation suites.

---

## 2. Core Modules Summary

| Module | Core Purpose | Exported Commands / APIs |
| :--- | :--- | :--- |
| **`devkit_core.base` / `devkit_core.core`** | Shared contracts and generic filesystem, Git, parsing and plugin primitives. | Internal library |
| **`devkit_dist.features.project`** | Project configuration and receipts. | Internal library |
| **`devkit.advisory`** | Standard library advisory protocol and error base classes. | `AdvisoryError`, `ArgumentError`, `ExitCode` |
| **`devkit_cli`** | The agent-first command boundary of `ARCH-08-1-agent-output` for any click command; `devkit_dist.adapters.cli` binds it to devkit (`CAP-CLI-agent-cli-toolkit`). | `Boundary`, `LazyGroup`, `echo_json`, `echo_notices` |
| **`devkit_dist.features.distribution`** (dist) | Bundle manifest validation, source snapshot/refresh, transaction engine, skill/subagent projection, configuration and receipt writing. | `sync` (with `--recover`), `add`, `remove`, `status` (with `--bundles`), `bundle snapshot`, `bundle refresh` |
| **`devkit_agt.features.rules`** (agt) | Deterministic static invariant checking, autofix, and convergence recheck. | `rules check`, `rules fix`, `rules phases` |
| **`devkit_agt.features.workflow`** (agt) | Multi-stage delivery procedures, stage evaluation, decision envelopes. | `workflow next`, `workflow envelope` |
| **`devkit_agt.features.worktree`** (agt) | Activity branch management and task worktree lifecycle. | `worktree start`, `worktree finish` |
| **`devkit_agt.features.gate`** (agt) | Git hook wrappers enforcing commit policies. | `gate install`, `gate run` |
| **`devkit_agt.features.compact`** (agt) | Bounded command execution with persistent log capture. | `devkit run` |
| **`devkit_docs.features.documents`** (docs) | Document model, index and memo, namespaces, references, graph projection and isolated Cypher reader, scoped choice reader with path and purpose evidence, browse and search; the public entrypoint-owner use case `usecases.owners` serves `list --file` and `devkit adaptive plan` (`CAP-DOCS-document-lookup`). | `docs resolve`, `docs refs`, `docs graph`, `docs list`, `docs choices`, `docs search` |
| **`devkit_docs.features.governance`** (docs) | Document rule implementations and the entrypoint path contract. It reads the freshness of a model through the public module `invariant_models.services.freshness`. | Library API (rule wrappers in the `docs` bundle) |
| **`devkit_docs.features.evidence`** (docs) | Contract marker validation (warning by default), the collected rule evidence index merged with declared evidence sources, its report, the computed rule status (`linked`, `unlinked`, `planned`, `partial`), the rule lookup (`CAP-DOCS-contract-evidence`) and the area rollup (`CAP-DOCS-document-lookup`). | `docs evidence`, `docs show`, the `devkit-contract` pytest plugin; Library API `AreaRollupUseCase`, `AreaListUseCase` |
| **`devkit_docs.features.invariant_models`** (docs) | The manifest, the input digests, the run record and the TLC run of the model of an invariant document (`CAP-DOCS-invariant-models`); feature edges `devkit_dist.features.project` and `devkit_docs.features.documents`. | `docs model check` |
| **`devkit_docs.features.remarks`** (docs) | The volatile remark store outside the document index: remark files, anchor digests, signals and the `docs-remarks` hygiene extension (`CAP-DOCS-volatile-remarks`); feature edges `devkit_dist.features.project` and `devkit_docs.features.documents`, and `evidence` reads it through the public `remarks.usecases.area` for the area rollup's `with_remarks` option (`ADR-volatile-remark-store`). | `docs remarks add`, `docs remarks list`, `docs remarks renew` |
| **`devkit_spec.features`** (spec) | Proposals, delivery, scope, worker inspection, wave validation, policy, entrypoints and lifecycle rules. | `spec new`, `spec proposal`, `spec policy`, `spec entrypoints`, `spec scope`, `spec worker`, `spec wave check` |
| **`devkit_dist.features.search`** (dist) | Lexical (BM25), dense (embeddings), and hybrid document retrieval. | Library API |
| **`devkit_dist.features.host`** (dist) | Host environment discovery and lifecycle event hook dispatch; `devkit status` reads its hook inspection. | `host hook` (hidden), `InspectHost` |
| **`devkit_agt.features.integration`** (agt) | Approval-bound integration through Host-authorized CLI operations. | `integration` |
| **`devkit_agt.features.generated`** (agt) | Tracking and deterministic regeneration of machine-generated files. | `generated check`, `generated regen` |
| **`devkit_agt.features.isolated_execution`** (agt) | Native commands at fixed commits in isolated background checkouts, with persistent inspection and explicit recovery. | `exec start`, `exec list`, `exec status`, `exec wait`, `exec cancel`, `exec clean` |
| **`devkit_agt.features.shared`** (agt) | Markers of shared symbols, the `[tool.shared]` configuration and the topic map; its grammar also serves the `shared-code` rules of the `harness` bundle. Feature edges `devkit_agt.features.rules` (file discovery through `WorkspaceCache`) and `devkit_dist.features.project` (`CAP-HARN-shared-code`). | `shared map` |
| **`devkit_dispatch.features.dispatch`** (dispatch) | Independent agent assignments with trusted launchers, private state, bounded artifact recovery and a packaged bridge to acpx (`CAP-DLV-agent-dispatch`). | `dispatch run`, `dispatch parallel`, `dispatch compare`, `dispatch status`, `dispatch stop`, `dispatch resume` |
| **`devkit_dispatch.features.codex`** (dispatch) | Headless Codex CLI runs: argument checks, model resolution, writer locks, run status and the read-only workspace fingerprint; no `devkit_agt` import (`CAP-DLV-codex-dispatch`). | `codex run`, `codex resume`, `codex status`, `codex fingerprint` |

The document wheel owns `devkit_docs/bundles/docs/bundle/`. Its auto-selected docs bundle carries shared
instructions, document rule wrappers, templates, steering context and the `doc-writer` role;
`devkit_essential/bundles/essential/bundle/` owns the generic subagents, the orchestration stance document and the
essential skills (`ADR-essential-delegation-package`); `devkit_spec/bundles/development/bundle/` owns both approaches’ assets.
No asset has two owners (`ADR-document-system`).


The project feature owns typed shared development approach inspection in devkit-dist.
It also implements `devkit context` for both approaches. The command reuses task resolution and
keeps assignment notes separate from sync and workflow records (`CAP-DIST-working-context`).
The development bundle owns approach-specific recovery instructions. Integration in devkit-agt owns approved Git effects and scoped cleanup, without content readiness. The Host runs branch checks and fresh-process final checks after synchronizing landed dependencies. SDD rule applicability and mutation judgments remain in devkit-development. The common committed-ownership repository reads workflow anchor frontmatter without importing the
workflow engine or optional SDD tooling. `RULE-architecture` enforces these dependency edges.

## 3. Isolated execution ownership

`devkit_spec.cli` mounts `spec wave check` from `devkit_spec.features.worker`. Its `CheckWaveUseCase` validates
the Unit's task graph and declared boundaries. The worker feature uses the public task reader in
`devkit_spec.features.entrypoints.repositories.bundle` through the worker → entrypoints dependency declared in
`.devkit/architecture.toml` and enforced by `RULE-architecture`. The activity orchestrator dispatches leaves
and verifies their combined work in the activity checkout (`DESIGN-spec-wave-execution`).

`devkit_agt.features.isolated_execution` owns the separate `exec` lifecycle, typed use cases and persistent run evidence. Its repositories hold the captured standard-library supervisor, process observations and atomic records; its services apply observation/cancellation/cleanup policy. The only feature edges are to `devkit_agt.features.worktree` and `devkit_dist.features.project`, declared in `.devkit/architecture.toml`.

Worktree repositories own execution-only detached checkout creation and guarded removal without activity branches, Units, merge/push or post-finish effects. The supervisor captures that implementation before launch and uses a base interpreter independently of changing main imports/dependencies. Compact `devkit run` remains synchronous and imports no isolated-execution manager. Generic integration and git-operator gain no test supervision (`ADR-isolated-test-runs`, `CAP-HARN-isolated-execution`).
