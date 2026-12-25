---
id: CAP-VIEW-repository-viewer
title: "Local Repository Viewer"
summary: "A read-only local repository page served by `devkit viewer serve`: dashboard lists, roadmaps, proposal and spec bundles, file browsing with formal references and source-safe supporting files, the release handbook, and a capability area's computed status in the Areas tab."
area: viewer
status: active
usecases: [UC-read-formal-document, UC-read-area-status]
entrypoints:
  - extensions/devkit-viewer/src/devkit_viewer/
  - extensions/devkit-viewer/frontend/src/
created_at: 2026-10-19
---

# [CAP-VIEW-repository-viewer] Local Repository Viewer

The `devkit-viewer` distribution gives people a screen for what agents read through `devkit spec`: the Living Spec,
proposals, specs and milestones (`ADR-roadmap-and-milestones-ledger`). It mounts
`devkit viewer` under the `devkit` command line (`CAP-HARN-command-mount`). It is an internal tool with one host,
`devkit viewer serve`, and no published or vendored library. The server's choices are `ADR-internal-repository-viewer`,
`ADR-release-handbook` shapes the reading tab, `ADR-viewer-reduction` trims the views and
`ADR-viewer-area-status-data-path` adds the area status. Command quick reference:
[reference](../../../reference/development/reference/viewer.md).

## 1. Serving

`devkit viewer serve [--repo PATH]... [--scan DIR]... [--port N]` registers repositories, binds `127.0.0.1:<port>`
(default `8765`, `0` for any free port), prints one line and serves in the foreground until `SIGINT` or `SIGTERM`,
then exits `0`:

```text
[VIEWER: url=http://127.0.0.1:8765/ repos=3]
```

Nothing else is written to stdout. Request logs are `[INFO]` lines on stderr under `-v` only.

- **Registration**: `--repo` names the top level of a Git work tree; `--scan` adds each direct child that is such a
  top level and holds `.devkit/config.toml`; with neither, the devkit project containing the current directory is
  served. A repository's ID is its directory name.
- **Refusals** (exit `2`, before anything is served): `VIEWER_REPO_DUPLICATE` (two registered directories share a
  name), `VIEWER_REPO_INVALID` (a `--repo` that is not a Git top level), `VIEWER_NO_REPOSITORY` (nothing to serve),
  `VIEWER_PORT_IN_USE`.
- It is not a daemon (`ARCH-01-introduction-and-goals` §3.4): a person starts and stops it.

## 2. Reading the working tree

Ordinary tree and blob endpoints read saved files below the registered repository root. They include uncommitted and untracked files. A request path is repository-relative; absolute paths, `.git` segments, `.` segments, `..` segments, empty segments and backslashes are invalid. Symlinks and `.git` directories are omitted from listings and cannot be read. No content request starts Git or selects another branch.

| Endpoint (`GET`) | Answer |
| --- | --- |
| `/api/repos` | `{"repos": [{"id", "default_branch"}]}`, sorted by ID |
| `/api/repos/<id>/info` | `{"repo_id", "default_branch"}` |
| `/api/repos/<id>/tree?path=` | `{"items": [{"name", "path", "type": "tree"\|"blob", "size"?}]}`: one directory, directories first |
| `/api/repos/<id>/dashboard-list?path=<section>` | `{"items": [{"path", "content", "encoding": "utf-8"}], "errors": ["path: error"]}`: frontmatter only for `milestones`, `proposals` or `feedback` |
| `/api/repos/<id>/blob?path=` | `{"path", "encoding": "base64", "content", "size"}` |
| `/api/repos/<id>/areas` | `{"areas": ["<area>"]}`: the areas the `DOCS_AREA_UNKNOWN` fix lists for every namespace (§4.6) |
| `/api/repos/<id>/area?name=<AREA>` | the area object devkit-docs' `AreaRollupUseCase` returns for `<AREA>` over every namespace, as JSON (§4.6) |

`tree?path=<dir>&recursive=true` returns the same metadata fields for all descendants in one response. It reads no file bodies and applies the same path, symlink and `.git` exclusions as a shallow listing. The default listing remains one directory.

The dashboard listing reads candidate frontmatter through the closing YAML delimiter, without decoding document bodies. It follows the `devkit_core.core.frontmatter` grammar (a byte order mark, delimiters with trailing whitespace and a `...` closer are accepted) and returns each block normalized to `---` delimiters. An absent optional root is empty; discovery/read failures are listed in `errors`. Invalid section names return `400 VIEWER_PATH_INVALID`. The browser parses YAML and reports malformed entries. File paths and symlinks obey the same working-tree guards.

`default_branch` is the branch checked out in the registered work tree (`HEAD` when detached). An empty `path` is the root. Legacy `ref` and `source` query parameters are ignored and cannot select another branch or source. Errors are `{"error": {"code", "message"}}`: `VIEWER_REPO_UNKNOWN`, `VIEWER_PATH_NOT_FOUND` (absent or a symlink), `VIEWER_NOT_FOUND` (no such endpoint or file) with `404`; `VIEWER_PATH_INVALID` (a leading `/`, a `.git` segment, a backslash, an empty, `.` or `..` segment) with `400`. The
area endpoints add `VIEWER_AREA_INVALID` with `400`, `DOCS_AREA_UNKNOWN` with `404` and `VIEWER_AREA_UNAVAILABLE` with
`500` (§4.6).

## 3. Local and read-only

- Bound to `127.0.0.1` only.
- A request whose `Host` header is not `127.0.0.1:<port>` or `localhost:<port>` is `403 VIEWER_HOST_REFUSED`, so a page
  on another site cannot read repository content through the browser by DNS rebinding. No response carries a CORS
  header.
- `GET` only: every other method is `405 VIEWER_METHOD_NOT_ALLOWED`. No endpoint writes, commits or fetches.
- **Approvals stay out**: the viewer records no gate decision, handoff choice or question answer
  (`CAP-DLV-human-interaction`) and runs no integration operation (`CAP-INT-mcp-services`).

Any other path serves a file the bundled app lists, looked up by its decoded path (`/` is `index.html`); anything
else is `404`, so no encoded `..` or absolute path reaches a file outside the bundle.

## 4. The page

The page is one application with a repository picker and a label for the checked-out branch. Its tabs read the registered working tree:

- **Dashboard**: milestones, proposal anchors and feedback load independently (§4.1).
- **Read** (view id `read`): the release handbook where `handbook/manifest.json` exists, else a note that the
  repository has none (§4.3).
- **Proposals** and **Specs**: `docs/work/proposals/PROP-*/proposal.md` and `specs/<YYYY-MM>/<bundle>/spec.md`, with their
  bundle files, filters and task progress.
- **Roadmap**: global and namespace milestones in the registered working tree (§5).
- **Areas** (view id `areas`): the capability areas of the registered working tree and the selected area's status
  (§4.6).
- **Files**: the repository working tree, with Markdown, frontmatter and Mermaid rendering.

Documents are parsed in the browser, except the area status of §4.6, which the server computes with the `devkit-docs`
installed with the viewer. The server never runs a repository's own devkit, and the other tabs read repositories
pinning different `devkit-docs` versions; a repository pinning another version may show area counts that differ from
what its own `devkit-docs` version computes. A document with unknown kinds or fields renders like any other; one
whose frontmatter is not valid YAML is listed among the documents that could not be read and the others are still
shown. Rendered Markdown and SVG pass through DOMPurify.

### 4.1 Dashboard loading and tab caches

- **Selective reads**: WHEN a local dashboard section opens, it MUST list frontmatter only for global and namespace milestone files matching §5, `docs/work/proposals/PROP-*/proposal.md` anchors, or non-README Markdown below any `feedback/` directory within `docs/` or `specs/`. Check: `tests/integration/features/browse/test_worktree.py` and `tests/integration/features/browse/test_namespace_roadmap.py`.
- **All eligible cards**: WHEN a section opens, it MUST list frontmatter once through `dashboardList`, read the body of every eligible entry and display all of them; there is no body paging, Load more or per-page Retry. Check: `frontend/src/features/dashboard/loading.test.ts` and `frontend/src/features/dashboard/DashboardView.test.ts`.
- **Ordering**: A section MUST display its cards in this order: milestones by active then planned; proposals by reviewing, draft then accepted; open feedback by critical, blocked, workaround then noise, followed by unknown severities. Each group sorts by ID, then path to resolve ties. Check: `frontend/src/features/dashboard/loading.test.ts` and `frontend/src/features/dashboard/dashboard.test.ts`.
- **Partial failure**: IF some body reads of a section fail, THEN the section MUST show the cards that read successfully and each failed path with its error, and its count MUST include the failed entries; Refresh is the retry. Check: `frontend/src/features/dashboard/loading.test.ts` and `frontend/src/features/dashboard/DashboardView.test.ts`.
- **Independent sections**: WHEN a section finishes, the dashboard MUST display its cards without waiting for other sections. Pending and failed sections MUST show loading or error state with an unknown count instead of a successful empty state. Check: `frontend/src/features/dashboard/DashboardView.test.ts`.
- **No dashboard cache**: Each dashboard load MUST list and read its sections again; the viewer keeps no dashboard list or page cache. Full document indexes and roadmap results remain reusable for 30 seconds after their successful completion for the same source identity and branch, and each source retains at most eight purpose entries. Aborted scans MUST NOT be cached. Check: `frontend/src/features/dashboard/DashboardView.test.ts` and `frontend/src/features/roadmap/RoadmapView.test.ts`.
- **Freshness**: WHEN the dashboard Refresh button is selected, the viewer MUST clear that source's caches and reload the sections. Expired entries reload on the next access. Browser reload clears memory; there is no background filesystem subscription. Check: `frontend/src/features/dashboard/DashboardView.test.ts`.
- **Disposal**: WHEN the repository or branch changes or a view is disposed, pending work MUST NOT publish to the replacement view or populate a refreshed cache generation. Check: `frontend/src/features/dashboard/DashboardView.test.ts` and `frontend/src/features/dashboard/loading.test.ts`.
- **Card selection**: WHEN a Dashboard proposal card is selected, the page MUST open that proposal in the Proposals
  tab, and the request MUST NOT apply in another tab. Check: `frontend/src/SddViewer.test.ts`.

### 4.3 Reading tab

The **Read** tab (view id `read`, titled "Release handbook") shows the release handbook of
`CAP-DLV-release-handbook` alone. The handbook is read through the ordinary `tree` and `blob` reads of §2, with their
path, symlink and `.git` guards; no endpoint serves it separately. Check:
`tests/integration/features/browse/test_handbook.py`.

- **Detection**: WHEN the tab opens, the viewer MUST read `handbook/manifest.json` through `blob` and treat a
  rejection matching `/^HTTP 404(?:\b|:)/` (§6) as no handbook. Check:
  `frontend/src/features/knowledge/HandbookMode.test.ts`.
- **Read budget**: WHEN the tab opens, it MUST read at most the manifest, `VERSION` and one page where a manifest
  exists, and the manifest alone where none does. Check: `frontend/src/features/knowledge/HandbookMode.test.ts`.
- **No index**: The tab MUST NOT list or read anything under `docs/` or `specs/`; following handbook links and
  switching languages read only `handbook/` pages. Check: `frontend/src/features/knowledge/HandbookMode.test.ts`.
- **Absence**: IF the manifest is absent, THEN the tab MUST show that the repository has no
  `handbook/manifest.json`. Check: `frontend/src/features/knowledge/HandbookMode.test.ts`.
- **Manifest failure**: IF the manifest read fails otherwise, is not JSON, or lacks a string `tag` or an `en` entry in
  `langs`, THEN the tab MUST show that error. Check: `frontend/src/features/knowledge/HandbookMode.test.ts`.
- **Pages**: A handbook page MUST render through the Markdown and DOMPurify path without the document index. Check:
  `frontend/src/api/handbook.test.ts`.
- **Links**: After sanitizing, a relative `.md` link inside the page's `handbook/<lang>/` MUST open that page in the
  tab; any other relative link MUST be shown as unavailable and read nothing; an `http` or `https` link MUST open a
  new browsing context with `rel="noopener noreferrer"`. Check: `frontend/src/api/handbook.test.ts` and
  `frontend/src/features/knowledge/HandbookMode.test.ts`.
- **Fragments**: A fragment MUST scroll to the element whose `id` equals it, else to the matching heading, so heading
  slugs and raw `<a id>` anchors both resolve. A missing page shows its error and a `Handbook home` entry. Check:
  `frontend/src/features/knowledge/HandbookMode.test.ts`.
- **Language**: The language switch MUST list the manifest's `langs` and keep the page path; the choice is remembered
  in browser storage for all repositories, and without one the tab starts with the browser language when listed,
  else `en`. Check: `frontend/src/features/knowledge/HandbookMode.test.ts`.
- **Staleness**: The header MUST order the manifest tag against `v<VERSION>` read as a file
  (`ADR-release-handbook`): ahead names the snapshot as prepared for the upcoming release, equal shows
  the tag and generation date, behind adds a non-alert note naming both versions, and an
  absent or unparsable `VERSION` shows the tag and date only. Check:
  `frontend/src/features/knowledge/HandbookMode.test.ts`.

### 4.5 Formal documents and supporting files

`UC-read-formal-document`, `UX-browse-formal-documents`, `UX-formal-document-relations` and
`UX-read-supporting-artifact` describe the reading flow. Core identity and ownership remain with
`CAP-DOCS-document-model` and `CAP-DOCS-documentation-ownership`.

The document index serves Files, the Proposals and Specs tabs and the references panel:

- **ID links**: A `[ID]` prose reference or an inline code span holding exactly one ID of a document in the index,
  UX, DESIGN, DOMAIN and OPS IDs and unambiguous same-prefix aliases included, MUST link to that document. Check: `frontend/src/api/documents.test.ts`.
- **One index**: For a data source and branch, the document index MUST start only with a Proposals or Specs view or
  a rendered Files node with formal context; a view change MUST reuse an unexpired completed index. Check:
  `frontend/src/SddViewer.test.ts`, `frontend/src/features/knowledge/FormalReading.test.ts` and
  `frontend/src/features/dashboard/loading.test.ts`.
- **Recursive scan**: The local source answers recursive metadata requests (§2), so a scan makes no HTTP call per
  directory.

1. **Identity**: WHEN a formal document is read, the viewer MUST resolve canonical identities before same-prefix
   aliases and leave missing or ambiguous written IDs unavailable. The permissive ID recognizers include
   underscores; canonical path validity remains a core governance concern.
2. **Independent detail**: The viewer MUST exclude role artifacts from canonical identities and reference graph
   nodes while retaining independently identified peer details.
3. **Current context**: Rendered formal nodes and identified documents declaring related_designs, related_domains or
   related_operations in Files and in Proposals or Specs bundles MUST share outgoing/incoming typed and visible
   prose references over the loaded index, including references from any indexed kind. Rows retain direction,
   field, written alias, canonical identity and status; aliases create no graph edge.
4. **Uncertainty**: IF known metadata is malformed or an index read fails, THEN the panel MUST retain the body,
   successful rows and incomplete information with reload; missing/ambiguous targets have no arbitrary link.
5. **Provenance**: The formal panel MUST label historical origin separately from current references and retain
   unknown metadata in inspectable metadata/raw source. Declared source entrypoints are not a source-liveness or
   semantic-validity claim.
6. **Source controls**: WHEN View raw or Rendered is selected in Files or on a Proposals or Specs bundle document,
   the viewer MUST switch the exact document source/body in place. Back from a reference or supporting file restores
   the prior reading context and position.
7. **Supporting reads**: WHEN a relative document/image/support link opens, the viewer MUST resolve it from the
   origin path and source through existing blob callbacks, preserving decoded fragments and cancellation.
   When a completed or returned spec outside feedback links to independent evidence at its previous path,
   retain the original if present. Otherwise open only the exact file under `docs/decisions/materials/` with
   the same suffix. In Files, check the anchor and tree metadata on demand without building an identity index.
8. **Bytes and formats**: The supporting reader MUST preserve UTF-8/base64 bytes, preview Markdown/Mermaid,
   readable CSV/diagram/source text and PNG/JPEG/GIF/WebP/AVIF or sanitized SVG, and leave other formats explicit
   with download from available bytes. It MUST NOT decode binary data as UTF-8 text.
9. **Image bounds**: A supporting preview MUST cap each blob at 8 MiB and each rendered article at 32 repository
   images and 16 MiB of image bytes. Relative image sources and srcset MUST NOT reach the viewer origin before
   source hydration; generated object URLs are revoked on replacement/disposal.
10. **Unavailable files**: IF a supporting read is missing, invalid or unsupported, THEN the reader MUST retain
    path, format/source context, explanation and Back; Retry applies to failed reads; raw/download controls require available readable
    source/bytes.
11. **Index budget**: Raw files, supporting artifacts and handbook reads MUST NOT request an identity index solely
    by opening. Switching a Files node with formal context to rendered mode may request it.
12. **Delivered layout**: The viewer MUST derive a DESIGN or DOMAIN document's area from its logical path and label
    DESIGN anchors by canonical bundle ID alongside their title. Core `CAP-DOCS-document-model` owns canonical
    path/area validity.
13. **Support inventory**: WHEN a formal context is indexed, the viewer MUST list every non-anchor DESIGN bundle
    file at any depth, or the adjacent ID/artifacts files for DOMAIN/OPS, from the same source tree inventory.
    List selection uses the existing source-bound supporting reader and Back.
14. **Support identity isolation**: The viewer MUST exclude all non-anchor DESIGN bundle files from canonical
    identities, graph nodes and counts, including stray identified Markdown, nested anchors and README.
    Orphan support has no canonical node; generic Files still reads it.
15. **Inventory budget**: Supporting lists MUST reuse the document scan's tree inventory without per-document
    whole-tree scans or reading supporting blobs until requested.
16. **Living Spec status labels**: The viewer MUST show the status of every capability, use case, UX, architecture,
    design, domain and operations document in its frontmatter header, with one label style for each of `planned`,
    `active` and `retired`.
17. **Archived formal documents**: WHEN a formal document or its supporting file lies under an archive, the viewer
    MUST classify its area, namespace, artifact status and support ownership by its logical path
    (`CAP-DOCS-document-model#logical-path`), and read each file at its physical path.
18. **Failed folder read**: IF the read of a folder or file in Files fails, THEN the viewer MUST show the error, also
    beside a supporting file, and MUST NOT keep the list of another folder. Check: `frontend/src/SddViewer.test.ts`.

The viewer does not repair stale source anchors, orphan artifacts or repository governance errors. Canonical aliases
follow current identities; ordinary obsolete file paths remain unavailable rather than becoming alias redirects.
Tree/blob APIs apply their byte, traversal and symlink guards to every formal root.

### 4.6 Area status

`UC-read-area-status` and `UX-area-status` describe the reading flow; `ADR-viewer-area-status-data-path` decides the
data path. The area endpoints need the optional extra `devkit-viewer[docs]`; the base wheel and the other endpoints
never load `devkit-docs`.

1. **Area rollup endpoint**: WHEN `/api/repos/<id>/area?name=<AREA>` is requested, the viewer MUST answer the area
   object `AreaRollupUseCase().execute(root, <AREA>, all_namespaces=True, read_only=True).to_dict()` returns for that
   repository's working tree (`CAP-DOCS-document-lookup` section 3.8), computed on that request with the `devkit-docs`
   installed with the viewer. Check:
   `tests/integration/features/browse/test_area.py`.
2. **Area list**: WHEN `/api/repos/<id>/areas` is requested, the viewer MUST answer the areas `AreaListUseCase` returns
   for every namespace of that repository, the list the `DOCS_AREA_UNKNOWN` fix of `AreaRollupUseCase` names. Check:
   `tests/integration/features/browse/test_area.py`.
3. **Default layer only**: WHEN the viewer computes an area rollup or list, it MUST request no evidence, no active work
   and no other opt-in layer, and MUST NOT start Git or another process. Check:
   `tests/integration/features/browse/test_area.py`.
4. **Area reads write nothing**: WHEN an area endpoint answers, the viewer MUST NOT write a file, the document index
   parse memo included. Check: `tests/integration/features/browse/test_area.py`.
5. **Area name required**: IF the area endpoint is requested without a non-empty `name`, THEN it MUST answer `400`
   with code `VIEWER_AREA_INVALID`. Check: `tests/integration/features/browse/test_area.py`.
6. **Unknown area**: IF no indexed document of the repository carries the requested area, THEN the area endpoint MUST
   answer `404` with code `DOCS_AREA_UNKNOWN` and the rollup's message. Check:
   `tests/integration/features/browse/test_area.py`.
7. **Area unavailable**: IF the area rollup or list cannot be computed (`devkit-docs` is not installed, the YAML
   binding is missing or the document index load is refused), THEN the area endpoints MUST answer `500` with code
   `VIEWER_AREA_UNAVAILABLE` and a message naming the cause and its code; when the cause is the missing extra, the
   message names the extra `devkit-viewer[docs]`, the `viewer-docs` release variant and the viewer README. Every other
   endpoint MUST answer as before. Check: `tests/integration/features/browse/test_area.py`.
8. **Area view**: WHEN an area is selected in the Areas tab, the page MUST show the endpoint's summary, notices,
   capability rows, other documents, related decisions with their trace counts and operations guides, in that order,
   each list headed by its label and count, taking the count from the summary where it carries one (`caps`, `docs`,
   `adrs`, `ops`), and MUST NOT compute a rule or status count itself. Check:
   `frontend/src/features/areas/AreasView.test.ts`.
9. **Unrequested layers hidden**: The Areas tab MUST show no column or value for `linked`, `unlinked`, `active_work`
   or `blockers` and MUST ignore a key it does not know at any level of the area object, the summary included. Check:
   `frontend/src/features/areas/AreasView.test.ts`.
10. **Area navigation**: WHEN a row's full ID is selected in the area status, the page MUST open that document by its
    path in Files with a Back control naming the area, and Back MUST return to the Areas tab with the same area
    selected and request it again. Check: `frontend/src/SddViewer.test.ts`.
11. **Area freshness**: WHEN an area is selected, the page MUST request the area endpoint again; WHEN Refresh is
    selected, it MUST request the area list and the selected area again, and IF the selected area is no longer listed,
    THEN no area is selected and the page says that area is gone. The viewer MUST keep no area list or area rollup
    cache. Check: `frontend/src/features/areas/AreasView.test.ts`.
12. **Area disposal**: WHEN the repository changes or the Areas tab is disposed, pending area requests MUST be aborted
    and MUST NOT publish to the replacement view. Check: `frontend/src/features/areas/AreasView.test.ts`.

## 5. Roadmap

- **Discovery**: The dashboard and roadmap MUST discover `docs/work/roadmap/MS-*.md`, `docs/_archive/work/roadmap/MS-*.md`,
  `docs/packages/<name>/work/roadmap/MS-*.md` and `docs/packages/<name>/_archive/work/roadmap/MS-*.md`, with one nonempty
  package-directory segment, and the legacy `docs/roadmap/_archive/MS-*.md` and
  `docs/packages/<name>/roadmap/_archive/MS-*.md`, so that an upgraded project whose milestones have not moved loses
  none (`ADR-docs-root-archive-placement`).
  Check: `tests/integration/features/browse/test_namespace_roadmap.py` and
  `frontend/src/api/milestones.test.ts`.
- **Registration independence**: Discovery MUST use structural paths without reading namespace registration;
  unregistered package directories also appear, and absent or malformed namespace configuration does not affect
  the candidate set. This visibility does not certify governance validity or exact CLI parity. Check:
  `tests/integration/features/browse/test_namespace_roadmap.py` and `frontend/src/api/milestones.test.ts`.
- **Partial reads**: IF a listed directory or candidate cannot be read, THEN the loader MUST retain successful
  results and name that failed path in its errors. Missing optional roots are empty; failed or aborted results do
  not enter caches. Check: `tests/integration/features/browse/test_namespace_roadmap.py` and
  `frontend/src/api/milestones.test.ts`.
- **Order**: `active`, then `planned`; `done` and `dropped` appear only with the history toggle. Within a status, by
  ID.
- **Readiness**: a milestone is ready when every milestone in its `depends_on` is `done` or `dropped`. A `depends_on`
  naming no milestone is shown as unknown and never counts as satisfied.
- **Source**: milestones and members come from the registered working tree. Other branches are not enumerated. Check: `frontend/src/features/roadmap/RoadmapView.test.ts`.
- **Members**: direct PROP anchors whose `milestone` names the milestone in the registered working tree. Rejected proposals are not members.
  SPEC milestone metadata is ignored, including historical metadata; SPECs never replace proposals by slug.
  The roadmap loader reads structural milestone and direct proposal anchors only. It resolves the complete global
  and namespace milestone set before filtering history, so hidden done/dropped prerequisites remain satisfied across roots. Direct proposals do not certify completion.
  One member per slug is displayed.

Archived milestone discovery MUST work through the dashboard header listing and the roadmap's `tree`/`blob` reads,
including post-load classification: done/dropped increase totalCount but not openCount. The roadmap reader reads
only the structural paths the Discovery rule lists; it does not scan unrelated package document bodies. History/detail/deep
links retain archived paths; reopened active files return to root browsing. Checks: dashboard loading/extraction,
roadmap and RoadmapView frontend tests; backend working-tree selective-header tests.

## 6. Frontend build and data source

`extensions/devkit-viewer/frontend/` is one Svelte 5 Vite application with one source tree under `frontend/src/`
(`ADR-internal-repository-viewer`). It is not packaged as a library: there is no component-library build output,
package `exports`, peer dependency or tarball.
Its test suite is also an evidence source of rule status (6.1).

- **Committed build**: The application MUST be built by Vite into `src/devkit_viewer/static/` and committed. It is the
  tracked generated artifact `viewer-assets` in `.devkit/generated.toml` (`CAP-GEN-tracked-artifacts`):
  `devkit generated check viewer-assets` rebuilds it from the lockfile in a clean checkout and fails when the
  committed build differs. Installing devkit from Git therefore needs no Node; only changing the frontend does.
- **One data source**: The page MUST read through one `RepositoryDataSource`, the local HTTP API of §2, whose members
  are all required: `info`, `tree(path)`, `treeRecursive(path)`, `blob(path)`, `dashboardList(section)`, `areas()`
  and `area(name)`, each taking an `AbortSignal`; `areas` and `area` reject with the status and the error body's
  `code` and `message`. It has no `refs` member and no `ref` argument, and the frontend keeps no discovery path for a source
  without these members.
- **Absent file**: `blob` MUST signal an absent file by rejecting with an error whose message starts with `HTTP 404`;
  the reading tab treats any other rejection of `handbook/manifest.json` as a failure (§4.3).

The roadmap's structural discovery reads `tree` and `blob` and adds no metadata field; `WorkingTreeReader` applies the
filesystem symlink exclusions of §2. Check: `frontend/src/api/milestones.test.ts` and
`tests/integration/features/browse/test_namespace_roadmap.py`.

The viewer has no review or shared-artifact route: `/review/<repo>/<generation>` and any shared path answer `404 VIEWER_NOT_FOUND`
like any other unknown endpoint.

### 6.1 Frontend contract evidence

The frontend suite is the evidence source `viewer` of `CAP-DOCS-contract-evidence` section 3.7, so a rule that only
frontend tests verify gets a computed status (`ADR-vitest-rule-tags`, `ADR-opt-in-vitest-contract-tags`);
`devkit docs show <rule ID>` lists the tagged tests of each rule of section 4.5. Collecting it needs Node and
the frontend dependencies (`just viewer install`; a task worktree without its own links the primary checkout's when
that checkout has them); without them the source reports unavailable
(`CAP-VIEW-repository-viewer#unavailable-frontend-source`), and its scope is this capability.

1. **Frontend contract tags**: A frontend test MAY name capability rules it verifies, and no rule requires one to;
   WHEN it names one, it MUST write it as a rule-ID tag, a string literal in the `tags` option of the test or of an
   enclosing `describe`; a tag containing `#` is a rule ID.
2. **Declared contract tags**: `frontend/vite.config.ts` MUST declare
   every rule-ID tag the tests use in `test.tags` and leave `strictTags` on, so a test carrying an undeclared tag
   fails its file in every `vitest run`.
3. **Frontend evidence source**: WHEN `scripts/viewer.sh contract-index`
   runs with `DEVKIT_CONTRACT_INDEX` set, it MUST collect the frontend tests through Vitest without running any test
   body and write to that path the index format of `CAP-DOCS-contract-evidence` section 4.5: each rule-ID tag of a
   test, its own or inherited, as a `rules` key; node `<test file relative to DEVKIT_WORKSPACE_ROOT>::<full test
   name>`; `counted` false with `reason` `skip` for a skipped or todo test and `xfail` for a `fails` test;
   `conditional` false.
   Entrypoints: `scripts/viewer.sh`
4. **No focused tests in evidence**: IF a collected frontend test has
   Vitest's `only` mode, THEN `scripts/viewer.sh contract-index` MUST exit non-zero naming the test and write no
   index, so a focused test never turns its siblings into excluded evidence.
   Entrypoints: `scripts/viewer.sh`
5. **Unavailable frontend source**: IF `scripts/viewer.sh contract-index` runs where `node` is not on `PATH` or
   `frontend/node_modules` is missing, THEN it MUST exit `69` with an error naming the missing piece and
   `just viewer install`, and write no index, so `devkit docs evidence` reports the source `viewer` unavailable
   instead of failed (`CAP-DOCS-contract-evidence` section 3.7); every other failure of the action keeps a non-zero
   exit other than `69`.
   Entrypoints: `scripts/viewer.sh`
6. **Contract tags in CI**: WHEN the CI `viewer` job runs, it MUST sync the full workspace environment, install the
   frontend dependencies and run `devkit docs evidence` over its default selection under `--strict`, so a declared
   tag that does not resolve or names a rule outside the source's `capabilities`, a failing source and an unavailable
   one each fail the job.
   Entrypoints: `.github/workflows/ci.yml`
