# devkit-docs

## Overview

The devkit document system for AI coding agents: the Living Spec document model (kinds, IDs, frontmatter, references,
aliases, namespaces and the document index), its lookup commands, contract evidence and document rules. It knows no
delivery process; devkit-spec builds on it. Layer: Platform and delivery (`packages/`, `ARCH-05-1-containers`). It
may require the foundation libraries, devkit-dist, devkit-agt and the content bundle devkit-essential.

## Provides

- The `devkit docs` command group (`devkit.commands`): `resolve`, `refs`, `graph`, `list`, `search`, `evidence`, `show` and
  `remarks`.
- The pytest plugin `devkit-contract` (`pytest11`), which validates `contract` markers at collection.
- The auto-selected `docs` bundle: writing instructions, templates, the `doc-writer` role file and the document rules.
- The `[tool.docs]` settings (document namespaces and evidence sources).
- The `devkit.context_documents` provider and the `devkit.hygiene` extensions `docs-adr-traces` and `docs-remarks`.
- The overlay entry point groups `devkit.docs.status_overlay`, `devkit.docs.active_work` and `devkit.docs.blockers`.

## Install and Quick Start

Installing devkit-spec installs devkit-docs. To use it on its own:

```bash
uv add --dev "devkit-docs @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-docs"
uv run devkit sync                     # deploy docs:core without SDD lifecycle assets
uv run devkit add docs:docs-skeleton   # optional absent document scaffolds
uv run devkit docs list                # the current Living Spec documents
```

Run `uv run devkit docs graph schema` for path tracing and query examples. Use `graph paths` to
find citations and `graph detail` to open their evidence. Run `uv run devkit docs graph changes --staged`
to review the commit index against HEAD. Omit `--staged` for working changes. Use a group's
`--detail HANDLE` with the same selection for the source lines or `--check` to verify the projection.
See [the docs reference](../../docs/development/reference/docs.md#review-citation-changes) for recovery.
Only `graph query` requires the optional
`graph` extra and extension-enabled SQLite 3.45 or newer.

The `search` extra enables dense and hybrid `devkit docs search`. Release wheels and other install forms:
[install guide](../../guides/INSTALL_GUIDE.md).

## Structure and Verification

- `src/devkit_docs/features/documents/`: the model, index, namespaces, references, overlays, trace parser, browsing,
  search, graph projection and the commands.
- `features/governance/`: document rule implementations and the stale-trace hygiene extension.
- `features/evidence/`: contract markers, the evidence index and sources, rule status, `evidence`, `show` and the area
  rollup use cases; `adapters/pytest_plugin.py` is its pytest transport.
- `features/remarks/`: volatile remarks; `base/`: the `DOCS_` errors and the document layout vocabulary;
  `bundles/docs/bundle/`: the `docs` bundle.
- Tests: `tests/{unit,integration,e2e}/`, helpers in `tests/support/`.

```bash
just test docs
```

## Documentation

- Reference: [devkit_docs](../../docs/development/reference/docs.md) (commands, plugin, configuration, codes, entry
  points, document placement, bundle and subagents).
- Capabilities: `CAP-DOCS-document-model`, `CAP-DOCS-document-lookup`, `CAP-DOCS-contract-evidence`,
  `CAP-DOCS-volatile-remarks`, `CAP-DOCS-namespaces`, `CAP-DOCS-docs-bundle`, `CAP-DIST-agent-projections`.
- Architecture: `ARCH-05-1-containers`, `ARCH-05-2-components`. Decision: `ADR-document-system`.
- Repository documentation starts at [docs/README.md](../../docs/README.md).
