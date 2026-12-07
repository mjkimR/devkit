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
directory; a legacy `ref` parameter is ignored.

```text
GET /api/repos                              {"repos": [{"id", "default_branch"}]}
GET /api/repos/<id>/info                    {"repo_id", "default_branch"}
GET /api/repos/<id>/tree?path=<dir>         {"items": [{"name", "path", "type": "tree"|"blob", "size"?}]}
GET /api/repos/<id>/tree?path=<dir>&recursive=true  {"items": [...descendant metadata...] }
GET /api/repos/<id>/dashboard-list?path=<section>  {"items": [{"path", "content", "encoding": "utf-8"}], "errors": []}
GET /api/repos/<id>/blob?path=<file>        {"path", "encoding": "base64", "content", "size"}
GET /api/repos/<id>/planning-proposals      {"sources": [{"id", "kind", "label", "slug"}], "items": [{"source", "path", "content", "encoding"}], "errors": []}
GET /api/repos/<id>/tree?path=<dir>&recursive=true&source=<source id>   the source's proposal directory
GET /api/repos/<id>/blob?path=<file>&source=<source id>                 one file of it
error                                       {"error": {"code", "message"}}
```

| Code | Status |
| --- | --- |
| `VIEWER_REPO_UNKNOWN`, `VIEWER_PATH_NOT_FOUND`, `VIEWER_NOT_FOUND` | 404 |
| `VIEWER_PATH_INVALID`, `VIEWER_SOURCE_PATH_REFUSED` | 400 |
| `VIEWER_SOURCE_UNKNOWN` | 404 |
| `VIEWER_HOST_REFUSED` | 403 |
| `VIEWER_METHOD_NOT_ALLOWED` | 405 |

The dashboard loads each section independently: `dashboard-list` supplies the frontmatter that sorts and counts the section, then the body of every eligible entry is read and all cards are shown, with no paging. A failed body read shows its path and error beside the other cards and still counts. Dashboard sections are not cached; Dashboard Refresh clears the source's caches and reloads saved changes. The document index and roadmap are reused for 30 seconds across tab switches. Recursive tree reads list metadata only and omit symlinks and `.git`.

Dashboard and roadmap milestone discovery covers global `docs/roadmap/` and `docs/_archive/roadmap/`, the same two
directories under each direct `docs/packages/<name>/`, and the legacy `roadmap/_archive/` of each root. Both routes use structural paths without
reading namespace registration, so unregistered directories can appear and namespace config errors do not change
visibility. Cross-root archived prerequisites and direct proposal membership resolve over the complete set before
history is filtered. The local filesystem reader applies the symlink exclusions. Missing optional roots are empty; listed-root failures remain visible without erasing successful roots.

The **Read** tab (view id `book`) opens `handbook/<lang>/README.md` where `handbook/manifest.json` exists, through the
ordinary `blob` read: the manifest, `VERSION` and one page, nothing under `docs/` or `specs/`. Without a manifest it
says so after that one read. The header orders the manifest tag against `v<VERSION>` and notes a snapshot behind the
repository. The Living Spec book is computed only after `Living Spec book` is selected, and the request lasts until
the repository or branch changes. The page always opens on the Dashboard, and its address keeps only the repository.
Contract: `CAP-VIEW-repository-viewer` §4.3.

Proposals under Planning overlay the checkout's: a separate `planning-proposals` request reads
`docs/proposals/PROP-<slug>/proposal.md` from each `plan-<slug>` worktree (saved files), else the local branch
(local branches merged into the checkout are skipped; remote-tracking refs are not read), through one
`git worktree list`, one `git for-each-ref` and one `git cat-file --batch`. Cards update in place with a source badge
(`worktree plan-x`, `plan-x`) and Planning-only proposals are appended; the overlay is requested again on every
dashboard or Proposals load and never cached or used for ordering. Source IDs are `worktree:plan-<slug>` and
`branch:plan-<slug>`; `source` is accepted only by `tree` and `blob` for paths in
that source's proposal directory. Nothing fetches, calls `gh` or writes; the roadmap and every other tab read the
checkout.

## Frontend

```bash
just viewer install   # npm ci in packages/devkit-viewer/frontend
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
`node_modules` is missing. A new task worktree does not share the base checkout's dependencies and its setup
(`just init`) does not install them: run `just viewer install` there before frontend work.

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

## Formal document reading

Read groups include Domain, Designs and Operations in the order owned by `CAP-VIEW-repository-viewer` §4.3.
Book search matches canonical/alias IDs and text; Include retired exposes historical formal entries. Explicit
ID/alias/path links can open one hidden target without exposing other retired entries. The shared Document context
panel shows current incoming/outgoing references and separately labelled provenance in Read and rendered Files.
View raw switches source in place; Back retains the parent reading context.

Relative supporting files use the same RepositoryDataSource.blob callback and selected branch/Planning source.
Markdown/Mermaid, text/CSV and safe images have previews; unsupported bytes retain an explicit download state.
No extra data-source member is required. The per-file preview limit is 8 MiB; an article permits 32 repository images
and 16 MiB total image bytes. Source/path guards, abort signals and disposable URLs apply to these reads.
The browser displays declared metadata and entrypoints without certifying core governance or source liveness.

Handbook citations recognize DESIGN, DOMAIN and OPS sources/aliases. Handbook coverage remains CAP/UC and generated
membership remains accepted ADRs/completed specs; this support performs no handbook refresh.


Designs and Domain are grouped by area. Design anchors are area-scoped `<ID>/design.md` bundles, labelled by
canonical ID. The shared context lists every other bundle file at any depth as supporting content; Domain/OPS
list adjacent ID/artifacts support. The source tree inventory is reused without prefetching support blobs.
Invalid identified support, nested design anchors and orphan files never become canonical nodes or graph identities.
