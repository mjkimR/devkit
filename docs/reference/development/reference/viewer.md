# devkit_viewer

A local, read-only page for the Living Spec, proposals, specs and roadmap of devkit repositories, from the
`devkit-viewer` distribution. Semantics: `CAP-VIEW-repository-viewer`.

## Usage

```bash
uv run devkit viewer serve                          # the devkit project containing the current directory
uv run devkit viewer serve --repo ../a --repo ../b  # top levels of Git work trees; the ID is the directory name
uv run devkit viewer serve --scan repos/            # each direct child holding .devkit/config.toml
uv run devkit viewer serve --port 0                 # any free port (default 8765)
uv run devkit viewer --version
```

`serve` binds `127.0.0.1` only and runs in the foreground until `SIGINT` or `SIGTERM`, then exits `0`. `-v` prints one
`[INFO]` line per request on stderr.

## Output

```text
[VIEWER: url=http://127.0.0.1:8765/ repos=3]
```

`serve` prints the `[VIEWER: ...]` line once it listens. `devkit viewer --version` prints
`[VERSION: devkit-viewer 0.1.0]` on its own.

| Code | Exit | When |
| --- | --- | --- |
| `VIEWER_REPO_DUPLICATE` | 2 | Two registered repositories have the same directory name |
| `VIEWER_REPO_INVALID` | 2 | A `--repo` path is not the top level of a Git work tree |
| `VIEWER_NO_REPOSITORY` | 2 | No `--repo`, no eligible `--scan` child, and not inside a devkit project |
| `VIEWER_PORT_IN_USE` | 2 | The port is already bound on `127.0.0.1` |

## HTTP API

`GET` only; another method is `405`, a `Host` other than `127.0.0.1:<port>` or `localhost:<port>` is `403`. The
checked-out branch (or `HEAD` when detached) is displayed. Tree and blob reads use saved files from the working
directory; legacy `ref` and `source` parameters are ignored.

```text
GET /api/repos                              {"repos": [{"id", "default_branch"}]}
GET /api/repos/<id>/info                    {"repo_id", "default_branch"}
GET /api/repos/<id>/tree?path=<dir>         {"items": [{"name", "path", "type": "tree"|"blob", "size"?}]}
GET /api/repos/<id>/tree?path=<dir>&recursive=true  {"items": [...descendant metadata...] }
GET /api/repos/<id>/dashboard-list?path=<section>  {"items": [{"path", "content", "encoding": "utf-8"}], "errors": []}
GET /api/repos/<id>/blob?path=<file>        {"path", "encoding": "base64", "content", "size"}
GET /api/repos/<id>/areas                   {"areas": ["<area>"]}  (needs devkit-viewer[docs])
GET /api/repos/<id>/area?name=<AREA>        the area object of devkit-docs' AreaRollupUseCase over every namespace
error                                       {"error": {"code", "message"}}
```

| Code | Status |
| --- | --- |
| `VIEWER_REPO_UNKNOWN`, `VIEWER_PATH_NOT_FOUND`, `VIEWER_NOT_FOUND` | 404 |
| `VIEWER_PATH_INVALID`, `VIEWER_AREA_INVALID` (area without a non-empty `name`) | 400 |
| `DOCS_AREA_UNKNOWN` (no document carries the area) | 404 |
| `VIEWER_AREA_UNAVAILABLE` (no `devkit-viewer[docs]`, missing YAML binding or refused index load) | 500 |
| `VIEWER_HOST_REFUSED` | 403 |
| `VIEWER_METHOD_NOT_ALLOWED` | 405 |

The dashboard loads each section independently: `dashboard-list` supplies the frontmatter that sorts and counts the section, then the body of every eligible entry is read and all cards are shown, with no paging. A failed body read shows its path and error beside the other cards and still counts. Dashboard sections are not cached; Dashboard Refresh clears the source's caches and reloads saved changes. The document index and roadmap are reused for 30 seconds across tab switches. Recursive tree reads list metadata only and omit symlinks and `.git`.

Dashboard and roadmap milestone discovery covers global `docs/work/roadmap/` and `docs/_archive/work/roadmap/`, the same two
directories under each direct `docs/packages/<name>/`. Both routes use structural paths without
reading namespace registration, so unregistered directories can appear and namespace config errors do not change
visibility. Before filtering history, the roadmap resolves cross-root archived prerequisites and matches
each milestone's `proposals` list to direct proposal anchors. The local filesystem reader applies the symlink exclusions. Missing optional roots are empty; listed-root failures remain visible without erasing successful roots.

The **Read** tab (view id `read`, titled "Release handbook") shows the release handbook alone: it opens
`handbook/<lang>/README.md` where `handbook/manifest.json` exists, through the ordinary `blob` read: the manifest,
`VERSION` and one page, nothing under `docs/` or `specs/`. Without a manifest it says so after that one read. The
header orders the manifest tag against `v<VERSION>` and notes a snapshot behind the repository. The page always opens
on the Dashboard, and its address keeps only the repository. Contract: `CAP-VIEW-repository-viewer` §4.3.

The **Areas** tab (view id `areas`) lists the capability areas of every namespace and shows the selected area's
status as devkit-docs' `AreaRollupUseCase` computes it over every namespace with the `devkit-docs` installed with the
viewer: default layer only, a read-only index load, no Git and no file written. It needs the optional extra
`devkit-viewer[docs]` (release variant `viewer-docs`); without it the tab shows `VIEWER_AREA_UNAVAILABLE` with the
install forms and the other tabs work. A row's full ID opens the document in Files with "Back to area <name>"; each
selection and Refresh request the area again, with no cache. Contract: `CAP-VIEW-repository-viewer` §4.6.

## Frontend

```bash
just viewer install   # npm ci in extensions/devkit-viewer/frontend
just viewer lint      # prettier --check
just viewer format    # prettier --write; applies what lint reports
just viewer check     # svelte-check
just viewer test      # vitest
DEVKIT_CONTRACT_INDEX=<file> just viewer contract-index   # the evidence source viewer: rule-ID tags to <file>
just viewer probe <abs-dir> [vitest args]   # vitest on the *.test.ts files of a directory outside src/ (review probes)
just viewer build     # rebuild the committed app under src/devkit_viewer/static/
uv run devkit generated check viewer-assets   # the committed build matches the sources
```

Every recipe but `install` and `contract-index` exits 2 with an error naming `just viewer install` when
`node_modules` is missing. A task worktree's setup (`just init`) does not install them; instead, every recipe but
`install` links the worktree's missing `node_modules` to the primary checkout's when that checkout has it (the
ignore rule covers the link), so no network is needed. Run `just viewer install` there for dependencies of its own:
it removes such a link before `npm ci`, leaving the primary checkout's untouched.

`just viewer contract-index` is the command of the evidence source `viewer` that `devkit docs evidence` runs
(`CAP-VIEW-repository-viewer` section 6.1): Vitest collects the tests without running them and the rule-ID tags of
each test are written to `DEVKIT_CONTRACT_INDEX`; a focused (`only`) test or a file that fails to collect exits `1`
and writes nothing. Without `node` on `PATH` or without `node_modules` it exits `69` naming `just viewer install`,
and `devkit docs evidence` reports the source unavailable (`EVIDENCE_SOURCE_UNAVAILABLE`) instead of failing; the
source runs only for a selection holding `CAP-VIEW-repository-viewer`, its `capabilities`. A tag that does not resolve
or names a rule outside that capability is dropped with the warning `EVIDENCE_MARKER_INVALID`; every other failure,
the exit `1` above included, fails the report with `EVIDENCE_SOURCE_FAILED`.

`just viewer probe` collects only the test files under the given absolute directory, for example a reviewer's
`<worktree>/scratch/review-NN/`, with the package's Vite config and every dependency the package declares resolved from
the package, so a probe imports `vitest`, `@testing-library/svelte` or a component by relative path like a test under
`src/`. It writes a temporary `.viewer-probe.vitest.config.mts` into that directory and removes it on exit. A failing
probe exits `1`; a relative or missing directory exits `2`.

The `viewer-verify` skill (bundle `devkit-dev`) checks a page change in a real browser over a small fixture repository.

## Formal document reading

Formal documents are read in Files and in Proposals or Specs bundles. The shared Document context panel shows current
incoming/outgoing references and separately labelled provenance for a rendered document with formal context; only
such a document, or a Proposals or Specs view, starts the document index. View raw switches source in place; Back
retains the parent reading context. Contract: `CAP-VIEW-repository-viewer` §4.5.

Relative supporting files use the same RepositoryDataSource.blob callback and selected branch.
Markdown/Mermaid, text/CSV and safe images have previews; unsupported bytes retain an explicit download state.
No extra data-source member is required. The per-file preview limit is 8 MiB; an article permits 32 repository images
and 16 MiB total image bytes. Source/path guards, abort signals and disposable URLs apply to these reads.
The browser displays declared metadata and entrypoints without certifying core governance or source liveness.

Handbook citations recognize DESIGN, DOMAIN and OPS sources/aliases. Handbook coverage remains CAP/UC and generated
membership remains accepted ADRs/completed specs; this support performs no handbook refresh.

Design anchors are area-scoped `<ID>/design.md` bundles, labelled by canonical ID. The shared context lists every
other bundle file at any depth as supporting content; Domain/OPS list adjacent ID/artifacts support, and INV every file under its adjacent ID directory. The source tree
inventory is reused without prefetching support blobs. Invalid identified support, nested design anchors and orphan
files never become canonical nodes or graph identities.
