# devkit-viewer

## Overview

A local, read-only page for the documents of devkit repositories: the Living Spec, proposals, specs and the roadmap
of milestone documents. It binds to `127.0.0.1` only, answers `GET` only, reads saved working-tree content and writes
nothing; approvals stay where they are. Layer: Optional CLI extensions (`extensions/`, `ARCH-05-1-containers`),
mounted under the `devkit` command line through the `devkit.commands` entry point. Boundary: nothing outside
`extensions/` may require it; its optional `docs` extra requires `devkit-docs` (and through it `devkit-agt`) for the
area status only.

## Provides

- `devkit viewer serve`: prints `[VIEWER: url=http://127.0.0.1:<port>/ repos=<n>]` and serves until interrupted.
- Tabs: Dashboard, Read, Proposals, Specs, Roadmap, Areas and Files (behavior: `CAP-VIEW-repository-viewer`).
- The read-only HTTP API under `/api/repos/` (routes and error codes: [viewer reference](../../docs/reference/development/reference/viewer.md)).

## Install and Quick Start

```sh
uv add --dev "devkit-viewer @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=extensions/devkit-viewer"
uv add --dev "devkit-viewer[docs] @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=extensions/devkit-viewer"
```

The second form adds the `docs` extra the **Areas** tab needs; from a release, use the `viewer-docs` install variant
instead of `viewer` ([INSTALL_GUIDE](../../guides/INSTALL_GUIDE.md)). Without the extra, both area endpoints answer
`500 VIEWER_AREA_UNAVAILABLE` naming the extra, and the other tabs work unchanged.

```sh
devkit viewer serve                         # the devkit project containing the current directory
devkit viewer serve --repo ../a --repo ../b # several repositories
devkit viewer serve --scan repos/           # every devkit repository directly under repos/
```

## Structure and Verification

- `src/devkit_viewer/features/browse/`: `cli/` exposes the command, `http/` serves read-only routes, `usecases/`
  selects repositories, reads documents and computes the area status (`area.py`, the only module importing
  `devkit_docs`, lazily); `repositories/` reads saved working-tree files; `models/` holds repository identity and
  errors.
- `src/devkit_viewer/static/`: the committed app build, a tracked generated artifact (`viewer-assets`); rebuild it
  with `just viewer build`, and `uv run devkit generated check viewer-assets` refuses a stale one.
- `frontend/`: the page, one internal Svelte Vite application under `frontend/src/`. Only frontend changes need Node.
- Run `just test viewer` for the Python package. Frontend commands (details in the
  [viewer reference](../../docs/reference/development/reference/viewer.md#frontend)):

```sh
just viewer install   # npm ci in extensions/devkit-viewer/frontend
just viewer lint      # prettier --check
just viewer format    # prettier --write
just viewer check     # svelte-check
just viewer test      # vitest
DEVKIT_CONTRACT_INDEX=<file> just viewer contract-index   # the evidence source viewer
just viewer probe <abs-dir> [vitest args]                 # vitest on test files outside src/
just viewer build     # rebuild the committed app under src/devkit_viewer/static/
```

## Documentation

- Capability: `CAP-VIEW-repository-viewer`; use cases `UC-read-formal-document`, `UC-read-area-status`.
- Architecture: `ARCH-05-1-containers`, `ARCH-05-3-command-plugins`.
- Decisions: `ADR-internal-repository-viewer` (single host, server and working tree), `ADR-release-handbook` (reading
  tab), `ADR-viewer-reduction` (the removed book, supersession panel and Planning overlay) and
  `ADR-viewer-area-status-data-path` (the area status through the `docs` extra).
- Reference: [viewer](../../docs/reference/development/reference/viewer.md).
- Development approach: `CAP-DLV-project-policy`.
