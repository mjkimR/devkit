---
sources:
  ARCH-01-introduction-and-goals: 6e2e955557d46ddb8e4162489611f271b18513a0
  ARCH-03-context: da101a47ee997b3705720a96951abc661301ea62
  ARCH-05-1-containers: 03f378f54aae3483c29b0ad4e3003e1494543403
  CAP-DIST-content-packages: 32123818e6153302168cdab83e4b7ecbce4cc1c0
  CAP-DIST-sync-and-transactions: 35839dbb52be9ee0c4bf288b46c7669f2cfbd5cd
  CAP-DLV-adaptive-development: 679286604a1da860ca389dfc544d262609c0e042
  CAP-DLV-delivery-workflows: add4b30e63c2da9de4df0668b2708e8b7dd952ca
  CAP-DLV-release-handbook: c1a06e94c66b2be876f1bd4a94571441ca0df523
  CAP-DLV-sdd-baseline-adoption: 13a49ca1f1c122eb654b8e90a148a94d743cb1d2
title: devkit handbook
---

# devkit handbook

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `51ea5f162788`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

devkit gives coding agents such as Codex, Claude Code and Antigravity a shared set of instructions and checks.
You choose the tools a repository needs and decide which actions require your approval. The agent runs the
`devkit` CLI in the workspace and uses its results to decide what to do next.

## Where to start

- **Setting up a repository?** Start with [Adopt devkit](journeys/adopt-in-an-existing-repository.md).
  The [distribution guide](areas/distribution.md) explains package and bundle selection.
- **Joining a project?** Run `uv run devkit config show` to see its default development approach and where the setting came
  from. Then read [Concepts](concepts.md) for the terms you will see in an agent’s report.
- **Checking a release?** See the [changes](changes.md), [decisions](decisions.md) and [glossary](glossary.md).
  Follow a page’s source links to check the underlying contract.

## How a project works

`devkit-dist` supplies the CLI and can distribute agent assets on its own. After installing the selected wheels,
run `uv run devkit sync` to deploy the project’s bundles. The harness in `devkit-agt` adds checks, workflows,
Git hooks and worktrees. With `devkit-docs`, the agent can look up the project’s Living Spec under `docs/`.

The shared `[development]` table in `.devkit/config.toml` sets the default for new tasks.
Installing packages or syncing bundles leaves the default in place. To choose a different approach for
[one task](concepts.md#which-development-approach-applies), start your request with `/spec` or `/adaptive-dev`.

- **Spec-driven development** (`sdd`, the default) uses `devkit-spec`. The agent takes a request through the
  workflow that fits it. Start with [Route a development request](journeys/route-development-intent.md).
- **Adaptive development** (`adaptive-dev`) uses the opt-in bundle from `devkit-adaptive`. The agent advances
  one product goal at a time and keeps the context needed to resume. Start with [Advance an idea](journeys/advance-an-idea.md).
  You can stay with this approach or [adopt SDD](journeys/adopt-sdd-from-adaptive-development.md) after checking the product.

## Journeys

### Getting oriented

- [Adopt devkit in an existing repository](journeys/adopt-in-an-existing-repository.md)
- [Keep a local copy of bundle sources](journeys/snapshot-bundle-sources.md)
- [Find the right documents](journeys/find-the-right-documents.md)

### Exploring an idea

- [Discover and refine an idea](journeys/discover-and-refine-an-idea.md)
- [Research an idea and shape a roadmap](journeys/research-an-idea-and-shape-a-roadmap.md)
- [Explore a design problem](journeys/explore-a-design-problem.md)
- [Improve an interface and user flow](journeys/improve-an-interface-and-user-flow.md)
- [Choose command entry points](journeys/design-command-entrypoints.md)

### Adaptive development

- [Advance an idea and leave enough context to resume](journeys/advance-an-idea.md)
- [Extend adaptive development with a domain bundle](journeys/extend-adaptive-development.md)
- [Adopt SDD from adaptive development](journeys/adopt-sdd-from-adaptive-development.md)

### Spec-driven delivery

- [Route a development request](journeys/route-development-intent.md)
- [Plan a proposal and hand it off to Development](journeys/plan-and-hand-off-a-proposal.md)
- [Take a change through integration](journeys/drive-development-to-integration.md)
- [Handle problems and exceptions](journeys/handle-delivery-problems-and-exceptions.md)

### Working across branches

- [Run parallel work safely](journeys/run-parallel-work-safely.md)
- [Run a command in isolation](journeys/execute-an-isolated-command.md)
- [Resolve stale activity branches](journeys/resolve-stale-activity-branches.md)

### Review and maintenance

- [Read a capability area’s status](journeys/read-area-status.md)
- [Read a formal document and its supporting material](journeys/read-formal-document.md)
- [Keep the Living Spec consistent](journeys/keep-the-living-spec-consistent.md)
- [Run a maintenance sweep](journeys/run-a-maintenance-sweep.md)
- [Debrief an agent session](journeys/debrief-an-agent-session.md)

## Areas

| Area | What it covers |
| --- | --- |
| [advisory](areas/advisory.md) | Errors, warnings and notices with action codes |
| [cli](areas/cli.md) | Output conventions for Click tools |
| [collaboration](areas/collaboration.md) | How to spot overlapping work |
| [compact](areas/compact.md) | Short command results and full logs |
| [delivery](areas/delivery.md) | Development approaches, workflows, proposals and reviews |
| [distribution](areas/distribution.md) | Bundle selection, sync and asset ownership |
| [documents](areas/documents.md) | Document identity, search and evidence for rules |
| [gate](areas/gate.md) | Git hooks and commit policy |
| [generated](areas/generated.md) | Tracking machine-generated files |
| [governance](areas/governance.md) | Running and writing repository rules |
| [harness](areas/harness.md) | Agent guidance, command design and isolated execution |
| [host](areas/host.md) | Agent lifecycle events and native hooks |
| [integration](areas/integration.md) | Preparing, authorizing and verifying a merge |
| [search](areas/search.md) | Lexical, dense and hybrid search |
| [traceability](areas/traceability.md) | Following a document to the code it describes |
| [viewer](areas/viewer.md) | Browsing a repository in a local read-only viewer |
| [worktree](areas/worktree.md) | Activity branches and isolated checkouts |

## Sources

- [ARCH-01-introduction-and-goals](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/architecture/ARCH-01-introduction-and-goals.md)
- [ARCH-03-context](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/architecture/ARCH-03-context.md)
- [ARCH-05-1-containers](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/architecture/ARCH-05-1-containers.md)
- [CAP-DIST-content-packages](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-content-packages.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-release-handbook](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-release-handbook.md)
- [CAP-DLV-sdd-baseline-adoption](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md)
