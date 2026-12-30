---
sources:
  ARCH-01-introduction-and-goals: 4f31292373a6e8b4af0ba8230f9c9360f151eeee
  ARCH-03-context: da101a47ee997b3705720a96951abc661301ea62
  ARCH-05-1-containers: d7d9888d937af61e97acf8f0f9fd9ddced7a350f
  CAP-DIST-content-packages: b3ea83a599056148454e35a9db674fae58314c1f
  CAP-DIST-sync-and-transactions: e195a9f7167374fd324338950aa90af2dbe2df41
  CAP-DLV-adaptive-development: 85fd8614744e2c3d762d8f3ec65aa41e113f0016
  CAP-DLV-delivery-workflows: 24df8421f884de1af1a703ff3cefd0bb1228eff1
  CAP-DLV-release-handbook: e925ea890539690137e0ff12506a40e17afe9ac6
  CAP-DLV-sdd-baseline-adoption: f484d0aafde76d17eabe083bb1c92e58851f133e
title: devkit handbook
---

# devkit handbook

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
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

The optional `devkit-development` wheel supplies two development approaches together. After installing it, run
`uv run devkit add development` to deploy the bundle that contains both. The shared `[development]` table in
`.devkit/config.toml` sets the default for new tasks. Installing the wheel or selecting the bundle leaves that
default in place. To choose a different approach for [one task](concepts.md#which-development-approach-applies),
start your request with `/spec` or `/adaptive-dev`.

- **Spec-driven development** (`sdd`, the default) takes a request through the workflow that fits it.
  Start with [Route a development request](journeys/route-development-intent.md).
- **Adaptive development** (`adaptive-dev`) advances one product goal at a time and keeps the context needed to
  resume. Start with [Advance an idea](journeys/advance-an-idea.md).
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

- [ARCH-01-introduction-and-goals](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-01-introduction-and-goals.md)
- [ARCH-03-context](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-03-context.md)
- [ARCH-05-1-containers](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/system/architecture/ARCH-05-1-containers.md)
- [CAP-DIST-content-packages](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-content-packages.md)
- [CAP-DIST-sync-and-transactions](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/distribution/CAP-DIST-sync-and-transactions.md)
- [CAP-DLV-adaptive-development](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-release-handbook](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-release-handbook.md)
- [CAP-DLV-sdd-baseline-adoption](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md)
