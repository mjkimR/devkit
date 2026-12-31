# devkit-docs

## Overview

The devkit document system for AI coding agents: the Living Spec document model (kinds, IDs, frontmatter, references,
aliases, namespaces and the document index), its lookup commands, contract evidence and document rules. It knows no
delivery process; devkit-development builds on it. Layer: Platform and delivery (`packages/`, `ARCH-05-1-containers`). It
may require the foundation libraries, devkit-dist, devkit-agt and the content bundle devkit-essential.

## Provides

- The `devkit docs` command group (`devkit.commands`): `resolve`, `refs`, `graph`, `list`, `choices`, `search`, `evidence`, `show`,
  `model`, `remarks` and `skeleton`.
- The pytest plugin `devkit-contract` (`pytest11`), which validates `contract` markers at collection.
- The auto-selected `docs` bundle: writing instructions, templates, the `doc-writer` role file and the document rules.
- The `[tool.docs]` settings (document namespaces, evidence sources and the checker pin of models).
- The `devkit.context_documents` provider and the `devkit.hygiene` extensions `docs-adr-traces` and `docs-remarks`.
- The overlay entry point groups `devkit.docs.status_overlay`, `devkit.docs.active_work` and `devkit.docs.blockers`.

## Install and Quick Start

Installing devkit-development installs devkit-docs. To use it on its own:

```bash
uv add --dev "devkit-docs @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=packages/devkit-docs"
uv run devkit sync                     # deploy docs:core without SDD lifecycle assets
uv run devkit add docs:docs-skeleton   # optional absent document scaffolds
uv run devkit docs list                # the current Living Spec documents
```

Run `uv run devkit docs skeleton` to [compare installed starters](../../docs/reference/development/reference/docs.md#compare-documentation-starters).
For core, `--fix` creates missing guides in populated areas. For the full preset, run `uv run devkit sync`.
Use `--diff` to review additions before merging them by hand.

From the devkit repository root, compare who handles a small fix in Adaptive and explicit orchestration.

```bash
uv run devkit docs choices --owner CAP-DLV-adaptive-development --mode adaptive
uv run devkit docs choices --owner CAP-DIST-essential-bundle --mode explicit
```

Follow the `delegation` passages to their original decisions. In another project, substitute its
feature ID and mode. Add `--namespace <name>` for another package. Before applying a package limit,
verify the same feature currently adopts the exact project passage in that mode and the decision
grants that discretion. A planned link cannot establish current adoption. Use results without a
mode for discovery.

Add `--path src/cart.py --path tests/test_cart.py` to discover Intent records with matching declared
paths. A path alone can return no matches. Neither a path nor a purpose link grants adoption.
See [choice lookup](../../docs/reference/development/reference/docs.md#find-applicable-choices).

Keep verified, reusable internal and external findings in `reference/knowledge/<topic>/` under a project or package docs root.
Start a page from [knowledge.md](src/devkit_docs/bundles/docs/bundle/templates/knowledge.md).
For short definitions use the topic's single [glossary.md](src/devkit_docs/bundles/docs/bundle/templates/knowledge-glossary.md).
Both templates ship without seeding documents. Keep project terms in the background glossary and cite the project
decision for adoption. Save raw evidence in Materials without judging its future use. Verify the source and limits of each claim before reuse.

List a topic before selecting a glossary. For example, if the animation glossary defines a sprite pivot,
use its explicit key to open the definition and find citations even after the heading changes.

```bash
uv run devkit docs list knowledge --topic animation
uv run devkit docs search "sliding feet" --query "sprite pivot" --kind knowledge
uv run devkit docs resolve 'KN-animation-glossary#pivot'
uv run devkit docs show 'KN-animation-glossary#pivot'
uv run devkit docs refs 'KN-animation-glossary#pivot' --direction in
```

Run `uv run devkit docs refs ID --direction in` to see which documents cite one. Use
`uv run devkit docs graph paths ID --direction in` for further hops, citation counts and the cited rules. Run
`uv run devkit docs graph changes --staged` to review the commit index against HEAD. Omit `--staged` for working changes.
`uv run devkit docs graph detail HANDLE` opens the source lines of any listed hop, route or change. See
[the docs reference](../../docs/reference/development/reference/docs.md#follow-a-citation).
Only `graph query` requires the optional `graph` extra and extension-enabled SQLite 3.45 or newer. Read
`uv run devkit docs graph schema` before writing a statement.

Both UX matrices work without item keys. To trace actions to one Content item, end its list entry with
`{#item:files}` and each matching Trigger with `{item:files}` in the same UX document.
[UX writing](src/devkit_docs/bundles/docs/bundle/instructions/ux-writing.md#optional-item-keys) shows how to
reuse the key when an action appears in two states.

```bash
uv run devkit docs graph paths UX-browse-formal-documents --matrix element-action  # actions on this element
uv run devkit docs graph paths UX-browse-formal-documents --matrix step-element    # steps served by this element
uv run devkit docs graph detail HANDLE                             # source rows for one route
```

Replace `UX-browse-formal-documents` with a UX ID and `HANDLE` with a route's handle. Add `--direction in` to either
`paths` command to find actions that lead to the element.

The `search` extra enables dense and hybrid `devkit docs search`. Release wheels and other install forms:
[install guide](../../guides/INSTALL_GUIDE.md).

## Structure and Verification

- `src/devkit_docs/features/documents/`: the model, index, namespaces, references, overlays, trace parser, browsing,
  search, graph projection and the commands.
- `features/governance/`: document rule implementations and the stale-trace hygiene extension.
- `features/evidence/`: contract markers, the evidence index and sources, rule status, `evidence`, `show` and the area
  rollup use cases; `adapters/pytest_plugin.py` is its pytest transport.
- `features/invariant_models/`: the manifest, run and record of an invariant document's TLA+ model;
- `features/remarks/`: volatile remarks; `base/`: the `DOCS_` errors and the document layout vocabulary;
  `bundles/docs/bundle/`: the `docs` bundle.
- Tests: `tests/{unit,integration,e2e}/`, helpers in `tests/support/`.

```bash
just test docs
```

## Documentation

- Reference: [devkit_docs](../../docs/reference/development/reference/docs.md) (commands, plugin, configuration, codes, entry
  points, document placement, bundle and subagents).
- Capabilities: `CAP-DOCS-document-model`, `CAP-DOCS-document-lookup`, `CAP-DOCS-contract-evidence`,
  `CAP-DOCS-invariant-models`, `CAP-DOCS-volatile-remarks`, `CAP-DOCS-namespaces`, `CAP-DOCS-docs-bundle`, `CAP-DIST-agent-projections`.
- Architecture: `ARCH-05-1-containers`, `ARCH-05-2-components`. Decision: `ADR-document-system`.
- Repository documentation starts at [docs/README.md](../../docs/README.md).
