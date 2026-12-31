---
id: DESIGN-starter-origins
title: Recognizing shared documentation guides
status: active
summary: "Explains how sync recognizes intact guides after a package upgrade or receipt loss."
area: documents
related_capabilities: [CAP-DOCS-docs-bundle, CAP-DIST-workspace-ownership, CAP-DIST-sync-and-transactions]
entrypoints:
  - packages/devkit-dist/src/devkit_dist/base/docs_layout.py
  - packages/devkit-dist/src/devkit_dist/features/distribution/usecases/sync.py
  - packages/devkit-docs/src/devkit_docs/features/governance/usecases/docs_entrypoint.py
---

# [DESIGN-starter-origins] Recognizing shared documentation guides

An earlier guide may differ from the installed package because the author edited it or because
the package changed. Sync needs to distinguish those cases even in a clone without a receipt.

## Guide layout

For each of the six README paths in `CAP-DOCS-docs-bundle`, `render_guide` writes UTF-8 Markdown.
The first line contains the lowercase SHA-256 of the workspace-relative POSIX path encoded as
UTF-8, one NUL byte and the exact packaged body bytes, in that order. The second line directs
readers to optional project notes. A blank line separates it from the body.

For `docs/behavior/ux/README.md` and a body of `# UX` followed by one LF, the output is

```markdown
<!-- devkit-docs managed guide sha256=de5a3d6239e7cd66efe43c5ab7c13d5c21dcc1f8fe37a894c804b6efb9a5f1df -->
> Managed by devkit-docs. Keep project notes in `LOCAL.md` beside this file. Read it when present. Do not edit this guide.

# UX
```

## Upgrade decisions

Sync renders the existing body again at the requested path and compares the entire file.
This catches accidental edits to the notice and copies from another area. Anyone can regenerate
a marker, so the marker cannot establish authorship. The rule independently compares the whole
file with the installed version. An exact bare package body can also be adopted on first sync.
A conflict leaves project prose available for migration into `LOCAL.md`.

## Authority boundary

`CAP-DOCS-docs-bundle` owns guide locations and checks. `CAP-DIST-workspace-ownership` governs
replacement and `CAP-DIST-sync-and-transactions` governs preview and journaled writes.

## Update triggers

Recheck the example when `render_guide`, the path list, sync conflict handling or guide validation
changes. Run the following command from the workspace root.

```bash
uv run python -c 'from devkit_dist.base.docs_layout import render_guide; print(render_guide("docs/behavior/ux/README.md", b"# UX\n").decode())'
```
