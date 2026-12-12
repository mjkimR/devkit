# devkit-spec

## Overview

Spec-driven development (SDD) for AI coding agents: proposals, spec bundles, code entrypoints, the work-scope
registry, the lifecycle rules and SDD guidance, built on the devkit-docs document model. Layer: Platform and delivery
(`packages/`, `ARCH-05-1-containers`). It may require the foundation libraries, devkit-dist, devkit-agt and
devkit-docs.

## Provides

- The `devkit spec` command group (`devkit.commands`), mounted under the project's `devkit` executable: `proposal`,
  `new`, `policy`, `scope`, `entrypoints`, `wave` and `worker`.
- The `spec` bundle (`devkit.bundles`): instructions, skills, workflows, the lifecycle rules, role
  files, templates and an opt-in docs skeleton; the document rules ship in the `docs` bundle of devkit-docs.
- The `[tool.spec]` settings (`worktree`, `depth_escalation`, `scope`, `feedback`).
- The `devkit.docs.status_overlay`, `devkit.docs.active_work` and `devkit.docs.blockers` providers of devkit-docs.

## Install and Quick Start

uv resolves devkit-docs, devkit-agt, devkit-dist, devkit-core, devkit-cli and devkit-advisory from the same commit:

```bash
uv add --dev "devkit-spec @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-spec"
uv run devkit sync                     # deploy docs:core and spec:core
uv run devkit add docs:docs-skeleton   # optional: seed absent docs/ files, then leave them project-owned
uv run devkit spec policy              # effective approval, stage, Git, routing and feedback policy
```

Release wheels name their base dependencies explicitly because no package index serves them; see the
[install guide](../../guides/INSTALL_GUIDE.md). A project opts out of the bundle with `[presets] spec = false`. To
move an adaptive-dev project to SDD, follow the
[adaptive-development adoption guide](../../guides/install/adaptive-dev-sdd-adoption.md).

## Structure and Verification

- `src/devkit_spec/bundles/spec/bundle/`: the distributable agent assets.
- `src/devkit_spec/features/`: proposals, scope, entrypoints, worker, delivery, policy and governance; `cli.py`
  composes the command group, `base/errors.py` owns shared advisory contracts.
- Tests: `tests/unit/features/`, `tests/integration/{features,bundles/spec,package}/`, `tests/e2e/`, fixtures in
  `tests/support/spec_support/`; rule-owned tests stay with their rule folders.

```bash
just test spec
just smoke        # wheel installation, CLI mounting, bundle deployment and seeded document discovery
```

## Documentation

- Reference: [devkit_spec](../../docs/development/reference/spec.md) (commands, milestones, `wave check`,
  `worker inspect`, configuration, SDD adoption, package structure).
- Capabilities: `CAP-HARN-command-mount`, `CAP-HARN-agent-guidance`, `CAP-DLV-proposal-planning`,
  `CAP-DLV-proposal-handoff`, `CAP-DLV-delivery-workflows`, `CAP-DLV-project-policy`,
  `CAP-DLV-sdd-baseline-adoption`, `CAP-COLL-work-scope-registry`, `CAP-DOCS-document-model`.
- Architecture: `ARCH-05-1-containers`, `ARCH-05-2-components`. Decision: `ADR-document-system`.
- Repository documentation starts at [docs/README.md](../../docs/README.md); contributor setup in the
  [development guide](../../docs/development/setup.md).
