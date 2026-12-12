# devkit-viewer

A local, read-only page for the documents of devkit repositories: the Living Spec, proposals, specs and the
roadmap of milestone documents. It mounts `devkit viewer` under the `devkit` command line.

```sh
devkit viewer serve                         # the devkit project containing the current directory
devkit viewer serve --repo ../a --repo ../b # several repositories
devkit viewer serve --scan repos/           # every devkit repository directly under repos/
```

`serve` prints `[VIEWER: url=http://127.0.0.1:<port>/ repos=<n>]` and serves until interrupted. It reads
saved working-tree content and identifies each checkout's current branch, binds to `127.0.0.1` only, answers `GET` only and writes nothing. Approvals
stay where they are: the viewer records no decision.

The dashboard lists candidate frontmatter per section, then reads the body of every eligible entry and shows all cards in sorted order; a failed body read shows its path and error beside the others. Dashboard sections are not cached; Dashboard Refresh reloads saved changes. Document-index and roadmap results retain their 30-second caches across tab switches. Recursive metadata requests avoid one request per directory.

The tabs are Dashboard, Read, Proposals, Specs, Roadmap, Areas and Files. The **Read** tab shows the repository's release
handbook alone (`handbook/`, where `handbook/manifest.json` exists) in the remembered or browser language, with a
note when the snapshot trails `VERSION`; its cold load reads three small files and nothing under `docs/` or `specs/`.
Without a manifest it says so. Proposals and dashboard cards come from the registered checkout only.

Contract: `CAP-VIEW-repository-viewer`. Decisions: `ADR-internal-repository-viewer` (single host, server and working
tree), `ADR-release-handbook` (reading tab), `ADR-viewer-reduction` (the removed book, supersession panel and
Planning overlay) and `ADR-viewer-area-status-data-path` (the area status through the `docs` extra). Command
reference: [viewer](../../docs/development/reference/viewer.md).

## Areas tab and the `docs` extra

The **Areas** tab lists the capability areas of every namespace and shows the selected area's status: the area object
devkit-docs' `AreaRollupUseCase` returns over every namespace (`AreaListUseCase` for the list), served by
`/api/repos/<id>/areas` and `/api/repos/<id>/area?name=<AREA>`. The server computes it in process with the default layer only (no evidence,
active work or blockers), starts no Git or other process and writes nothing, the document index parse memo included.

The area status needs the optional extra `docs`, which installs `devkit-docs` (and through it `devkit-agt`); the base
wheel requires neither. Install the viewer with the extra from Git:

```sh
uv add --dev "devkit-viewer[docs] @ git+https://github.com/mjkimR/devkit.git#subdirectory=extensions/devkit-viewer"
```

From a release, use the `viewer-docs` install variant of the release notes instead of `viewer`. Without the extra,
both area endpoints answer `500 VIEWER_AREA_UNAVAILABLE` naming the extra, and the other tabs work unchanged. The
counts follow the `devkit-docs` installed with the viewer, so a repository pinning another `devkit-docs` version may
count differently from what its own `devkit-docs` version computes.

## Layout

- `src/devkit_viewer/features/browse/`: `cli/` exposes the command, `http/` serves read-only routes,
  `usecases/` selects repositories, reads documents and computes the area status (`area.py`, the only module
  importing `devkit_docs`, lazily); `repositories/` reads saved
  working-tree files, and `models/` holds repository identity and errors. Models never import repository implementations.
- `src/devkit_viewer/static/`: the committed app build, a tracked generated artifact (`viewer-assets` in
  `.devkit/generated.toml`). Rebuild it with `just viewer build`; `devkit generated check viewer-assets` refuses a
  stale one.
- `frontend/`: the page, one Svelte Vite application with one source tree under `frontend/src/`. It is an internal
  app, not a library. `just viewer <lint|check|test|build>` runs its checks; only those changing the frontend need
  Node.

Dashboard and roadmap discover global `docs/roadmap/` and `docs/_archive/roadmap/`, the same directories under each
direct `docs/packages/<name>/`, and the legacy `roadmap/_archive/` of each root. Discovery follows structural paths without a namespace registry, so unregistered directories
also appear; it does not certify document validity. Cross-root dependencies and direct proposals resolve over the
combined set before history filtering. History, totals and detail paths remain available; open counts exclude
done/dropped. Missing optional roots are empty and failed roots retain errors alongside successful results.


Formal DESIGN, DOMAIN and OPS documents are read in Files and in Proposals or Specs bundles. Documents under a docs
root's `_archive/` are classified by their logical path (the path without `_archive/`) and read at their physical
path. Each frontmatter header shows a Living Spec document's `planned`, `active` or `retired` status. Rendered Files
and bundle documents with formal context share current incoming/outgoing reference context and separately labelled
provenance. View raw retains the reading context.
Parent-linked Markdown/Mermaid, CSV/source text and safe image previews use the existing `blob` reads; unsupported
bytes keep an explicit download state. Source/branch cancellation and object-URL cleanup apply. No additional
data-source member or document-engine dependency is required.

Design anchors are area-scoped `<ID>/design.md` bundles, labelled by canonical ID. The shared context lists every
other bundle file at any depth as supporting content; Domain/OPS list adjacent ID/artifacts support. The source tree
inventory is reused without prefetching support blobs. Invalid identified support, nested design anchors and orphan
files never become canonical nodes or graph identities.
