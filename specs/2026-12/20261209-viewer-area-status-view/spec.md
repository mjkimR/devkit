---
id: SPEC-viewer-area-status-view
title: Viewer Area Status View
summary: Adds a devkit-viewer Areas tab that renders a capability area's computed status from the devkit docs area JSON object, served by two read-only endpoints through the optional devkit-viewer[docs] extra.
status: in-progress
created: 2026-12-09
depends_on:
  - SPEC-area-status-rollup-and-adr-traces
related_capabilities: [CAP-VIEW-repository-viewer]
related_usecases: [UC-read-formal-document]
workflow: sdd-spec-feature
---

# [SPEC-viewer-area-status-view] Viewer Area Status View

## 1. Problem Statement & Motivation

Handed off from proposal PROP-viewer-area-status-view on 2026-12-09.
- **Preserved Materials**: `docs/materials/2026-12/20261209-viewer-area-status-view`
- Target Docs Blueprint: `PROP-viewer-area-status-view-target` (Living Spec targets for this plan and reconcile.md)

The owner reads a capability area's live status (its capabilities and rule status, related documents, decisions and
operations guides) as a recurring task and wants it in the repository viewer. `devkit docs area <AREA> --format json`
computes that status for agents in a terminal; the viewer lists documents by kind or lifecycle, never by area, and
shows no document's frontmatter `area`. The user treated the follow-up condition of `ADR-viewer-reduction` as met for
this new view and chose its data path and screen in Planning; `ADR-viewer-area-status-data-path` records the data path.

### 1.1 Hypothesis

A viewer view can render the object `devkit docs area <AREA> --all-namespaces --format json` prints without computing
any status itself, so the viewer and the CLI never disagree and the viewer gains no Git read.

### 1.2 Head-pinned facts

Evidence: `docs/materials/2026-12/20261209-viewer-area-status-view/20261209-viewer-area-status-view-evidence.md`,
rechecked on this branch after the merges of `SPEC-area-status-rollup-and-adr-traces` and `SPEC-area-blockers-overlay`.

- The rollup is `AreaRollupUseCase` in the `devkit_docs` `evidence` feature; its default layer reads the document
  index only. The JSON object is assembled in `devkit_docs/features/evidence/cli/area.py`, and since
  `SPEC-area-blockers-overlay` it carries the keys `area`, `summary`, `capabilities`, `documents`, `decisions`,
  `operations`, `blockers` and `notices`; `summary.blockers` and `blockers` are `null` without `--blockers`.
- A default `DocumentIndex.load` writes the parse memo `.devkit/transient/docs/document-index.json` when an entry
  changed; a load given a `read` function never writes it.
- The `devkit docs area` process runs `git rev-parse --show-toplevel` at start; the in-process use case starts none.
- devkit-viewer requires devkit-core, devkit-dist and devkit-advisory only (`ADR-viewer-without-harness-dependency`);
  `devkit-docs` requires `devkit-agt`. `packages/devkit-viewer/tests/integration/test_imports.py` enforces the import
  list.
- No areas-list command exists; the `DOCS_AREA_UNKNOWN` fix lists the areas of the selected documents, historical
  ones included.

### 1.3 Assumptions

1. The Areas tab reads every namespace (as `--all-namespaces`); the page's path-derived scope selector and
   devkit-docs' registered namespaces do not map one to one, so no scope selector is added (Planning decision).
2. The rollup's namespace selection receives `all_namespaces=True`, so the server's working directory does not affect
   the selection.
3. The area endpoints map the rollup's refusals by code: `DOCS_AREA_UNKNOWN` keeps its code at `404`; every other
   `AdvisoryError` of the load or selection, and a failed import of `devkit_docs` or its requirements, is `500
   VIEWER_AREA_UNAVAILABLE` whose message names the cause and its code.
4. The frontend reads an area endpoint's error body (`{"error": {"code", "message"}}`) so the tab can show the code
   and message; the other data source members keep their `HTTP <status>` rejection.
5. The UX review of the Screens draft ran in Planning (`ux-review-01` of PROP-viewer-area-status-view) and its
   findings are folded into the draft below; no second round runs at `specify`, and the Development closure reports
   every finding.

## 2. User Stories

- **US-1**: As a developer reading a repository, I want an Areas tab that lists the capability areas and shows the
  selected area's computed status, so that I read an area's capabilities, rule counts, documents, decisions and
  operations guides in the viewer instead of a terminal (new use case UC-read-area-status).
- **US-2**: As a developer, I want the viewer's area status to be exactly the object `devkit docs area` prints, so
  that the viewer and the CLI never disagree.
- **US-3**: As the viewer's maintainer, I want the base viewer wheel to stay free of the harness and its content
  requests to stay GET only, Git-free and write-free, so that `ADR-viewer-without-harness-dependency` and
  `CAP-VIEW-repository-viewer` §2 and §3 keep holding.
- **US-4**: As a reader who opens a listed document from an area, I want to return to that area; the document opens in
  the reading flow of `UC-read-formal-document`.

## 3. Non-Goals

1. **Scope Excluded**: opt-in rollup layers in the viewer: no evidence (`--with-evidence`), active work
   (`--active-work`), blockers (`--blockers`) or remarks column or value. **When to Reconsider**: a reader asks for
   one; it is a new change checked against the no-Git and no-write rules.
2. **Scope Excluded**: a scope selector or namespace filter on the Areas tab; the endpoints read every namespace.
3. **Scope Excluded**: document titles in the area status, a generic JSON renderer, an area cache or snapshot.
4. **Scope Excluded**: any change to the `devkit docs area` rules, text output or JSON keys (`CAP-DOCS-document-lookup`
   stays the contract of `SPEC-area-status-rollup-and-adr-traces` and `SPEC-area-blockers-overlay`); the serializer
   move and the shared area list change no observable byte of the CLI.
5. **Scope Excluded**: running a repository's own devkit or any subprocess from the viewer; `devkit-docs` as a
   required viewer dependency.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Shared serializer keeps the CLI object
- **Given** a fixture repository with an area carrying a capability, another document, a related accepted decision
  and an operations guide
- **When** `devkit docs area <AREA> --format json` runs, with and without `--blockers`
- **Then** it exits `0` and prints `AreaRollup.to_dict()` of the rollup, whose top-level key set is exactly `area`,
  `summary`, `capabilities`, `documents`, `decisions`, `operations`, `blockers`, `notices` and whose `summary` key set
  is exactly `caps`, `active`, `planned`, `rules`, `planned_rules`, `partial_rules`, `docs`, `adrs`, `ops`,
  `blockers`; a test pins both key sets.

### [AC-02] Area rollup endpoint answers the CLI object
- **Given** the viewer serves that fixture repository with the `docs` extra installed
- **When** `GET /api/repos/<id>/area?name=<AREA>` is requested
- **Then** it answers `200` with a JSON object equal to the object `devkit docs area <AREA> --all-namespaces --format
  json` prints for the same working tree (parity test), with `linked`, `unlinked`, `active_work`, `blockers` and
  `summary.blockers` all `null`.

### [AC-03] Area list endpoint
- **Given** the same repository, whose documents carry areas in mixed case, one only on a historical document
- **When** `GET /api/repos/<id>/areas` is requested
- **Then** it answers `200` with `{"areas": [...]}` listing exactly the areas the `DOCS_AREA_UNKNOWN` fix of
  `devkit docs area --all-namespaces` lists (historical included, case kept, sorted case-insensitively), and the CLI
  fix and the endpoint use one function.

### [AC-04] No Git, no process, no write
- **Given** the repository with a stale parse memo, or none, under `.devkit/transient/`
- **When** the area list and an area rollup are requested
- **Then** no subprocess starts during either request, and every file under `.devkit/transient/` is byte-identical
  (an absent memo stays absent) after both answers.

### [AC-05] Missing area name
- **Given** the viewer serves a repository
- **When** `GET /api/repos/<id>/area` is requested without `name`, or with an empty or blank `name`
- **Then** it answers `400` with `{"error": {"code": "VIEWER_AREA_INVALID", "message": ...}}`.

### [AC-06] Unknown area
- **Given** the viewer serves a repository where no document carries the area `nowhere`
- **When** `GET /api/repos/<id>/area?name=nowhere` is requested
- **Then** it answers `404` with code `DOCS_AREA_UNKNOWN` and the rollup's message `no document has the area nowhere`.

### [AC-07] Area status unavailable
- **Given** the `devkit_docs` import fails (the extra is not installed), or the index load is refused (for example the
  YAML binding is missing)
- **When** either area endpoint is requested
- **Then** it answers `500` with code `VIEWER_AREA_UNAVAILABLE` and a message naming the cause and its code; for the
  failed import the message names `devkit-viewer[docs]`, the `viewer-docs` release variant and the viewer README;
  and `/api/repos/<id>/info`, `tree` and `blob` answer `200` in the same server.

### [AC-08] Concurrent area requests
- **Given** a running viewer server
- **When** two area requests for the same area run concurrently
- **Then** both answer `200` with identical objects.

### [AC-09] Base wheel stays harness-free
- **Given** `packages/devkit-viewer/pyproject.toml`
- **When** its requirements and the viewer's imports are inspected
- **Then** `project.dependencies` names no `devkit-docs`, `devkit-agt` or `devkit-spec`; the optional extra `docs`
  pins `devkit-docs` to its exact workspace version; only the area use case module imports `devkit_docs`, inside its
  functions; and importing the HTTP server module loads no `devkit_docs` module.

### [AC-10] viewer-docs release variant
- **Given** a release inventory with `devkit-viewer` whose `docs` extra requires `devkit-docs`
- **When** `scripts/releases/install.py` builds the install commands
- **Then** a `viewer-docs` variant installs `devkit-viewer[docs]` with the closure including `devkit-docs` and
  `devkit-agt`, and the `viewer` variant's closure still excludes them.

### [AC-11] Data source members
- **Given** the frontend `RepositoryDataSource`
- **When** `areas(signal)` and `area(name, signal)` are called on the HTTP source
- **Then** they request `areas` and `area?name=<name>` and resolve the answers; on an error status they reject with an
  error carrying the status, the body's `code` and `message`.

### [AC-12] Areas tab and area list
- **Given** the page with a repository selected
- **When** the Areas tab (view id `areas`) opens
- **Then** it requests the area list, shows each area as secondary navigation and, with none selected, asks the reader
  to select an area; a repository with no area shows that it has none.

### [AC-13] Area status sections
- **Given** an area is selected and its rollup answered
- **When** the primary region renders
- **Then** it shows, in this order: Summary headed by its label with each value (Capabilities, Active capabilities,
  Planned capabilities, Rules, Planned rules, Partial rules, Documents, Decisions, Operations guides), then, each
  headed by its label and count (`caps`, `docs`, `adrs` and `ops` from the summary, else the number of rows), Notices,
  Capabilities (full ID, Status, Rules, Planned rules, Partial rules, Entrypoints), Other documents (full ID, Kind,
  Status), Decisions (full ID, Traces, Planned traces, Stale traces), Operations guides (full ID, Status); every value
  comes from the answer and the page computes no rule or status count; an empty section reads "None"; an area whose
  every count is zero says only historical documents carry it.

### [AC-14] Unrequested layers and unknown keys
- **Given** a rollup answer with `linked`, `unlinked`, `active_work`, `blockers` and extra unknown keys at the top
  level, in the summary and in rows
- **When** the area renders
- **Then** no column, label or value for those keys appears and the known sections render unchanged.

### [AC-15] Open a document and return
- **Given** a populated area
- **When** a row's full ID is selected
- **Then** the page opens that path in Files with a Back control labelled `Back to area <name>`, and Back returns to
  the Areas tab with the same area selected and requests its rollup again.

### [AC-16] Freshness without cache
- **Given** an area is selected
- **When** the area is selected again, or Refresh is selected
- **Then** each selection requests the area endpoint again; Refresh requests the list and the selected area again;
  if the area is no longer listed, no area is selected and the page says that area is gone; no list or rollup is
  served from a cache.

### [AC-17] Error states on the tab
- **Given** the area list or rollup request fails
- **When** the answer is `404 DOCS_AREA_UNKNOWN` or `500 VIEWER_AREA_UNAVAILABLE`
- **Then** the tab names the unknown area with Refresh, or shows the cause and code, and for a missing extra the
  extra `devkit-viewer[docs]`, the `viewer-docs` release variant and the viewer README; the other tabs stay usable.

### [AC-18] Repository change cancels area reads
- **Given** an area list or rollup request is pending
- **When** the selected repository changes
- **Then** the pending request is aborted, its answer is never shown, and the Areas tab loads the new repository's
  list.

## 5. Screens

### UX-area-status: Area status (`screen`)

Usecases: UC-read-area-status (new). Capabilities: `CAP-VIEW-repository-viewer`. Existing viewer components and
styles own visual treatment. The user chose the Areas tab arrangement (q2 candidate a); the document-header
alternative is dropped.

- **Purpose**: read one area's status and open its documents.
- **Content**: the primary region is the selected area's status; secondary navigation is the area list, as in
  Proposals and Specs. A tab-level Refresh sits above the primary region in every state but loading.
  - Area list: each area name; the selected one marked.
  - Primary region, in this order; Summary is headed by its label and lists each value, every other section is
    headed by its label and count (the summary's count where it carries one, else the number of rows); an empty
    section reads "None":
    - Summary: Capabilities (`caps`), Active capabilities (`active`), Planned capabilities (`planned`), Rules
      (`rules`), Planned rules (`planned_rules`), Partial rules (`partial_rules`), Documents (`docs`), Decisions
      (`adrs`), Operations guides (`ops`).
    - Notices: one line each.
    - Capabilities: full ID, Status, Rules, Planned rules, Partial rules, Entrypoints (a count).
    - Other documents: full ID, Kind, Status.
    - Decisions: full ID, Traces, Planned traces, Stale traces.
    - Operations guides: full ID, Status.
  - Each row's full ID is the link that opens it; decision rows open a decision, other rows a document.
  - An area whose every count is zero says that no current document carries it, only historical ones.
  - In Files after an Areas open: a Back control labelled "Back to area <name>".
- **States**: loading (list or rollup progress; the previous rollup is not shown; tabs stay available); unselected
  (the list is loaded and no area is selected: the primary region asks the reader to select an area); populated;
  empty (the repository has no area; other tabs remain); error (unknown area: the area is named and Refresh reloads
  the list; unavailable: the cause and its code, and for a missing extra the extra, the `viewer-docs` release variant
  and the viewer README; other tabs stay usable).

| Trigger | Step | From | To | Target | Capability | Feedback |
| --- | --- | --- | --- | --- | --- | --- |
| Open Areas | UC-read-area-status 1 | (none) | loading |  | `CAP-VIEW-repository-viewer` | List progress, then the unselected prompt |
| No area in repository | UC-read-area-status 1a | loading | empty |  | `CAP-VIEW-repository-viewer` | Empty explanation |
| Area status unavailable | UC-read-area-status 1b | loading | error |  | `CAP-VIEW-repository-viewer` | Cause and code; install pointer for a missing extra |
| Select area | UC-read-area-status 2 | unselected | loading |  | `CAP-VIEW-repository-viewer` | Selected area marked; rollup progress |
| Rollup shown | UC-read-area-status 3 | loading | populated |  | `CAP-VIEW-repository-viewer` | Section headings with counts |
| Open document | UC-read-area-status 4 | populated | populated | `UX-browse-formal-documents` | `CAP-VIEW-repository-viewer` | Document in Files with "Back to area <name>" |
| Back to area | UC-read-area-status 5 | populated | loading | back | `CAP-VIEW-repository-viewer` | Same area marked; rollup progress |
| Refresh | UC-read-area-status 3a | error | loading |  | `CAP-VIEW-repository-viewer` | List progress; unselected with a gone-area note if the area vanished |
| Repository change | UC-read-area-status *a | populated | loading |  | `CAP-VIEW-repository-viewer` | Pending reads cancelled; list progress |

Register row for `docs/steering/ux-objects.md`:

| Object | Role | Representations | Calls to action |
| --- | --- | --- | --- |
| Area rollup | Developer reading repository | Area list entry, summary counts, capability, document, decision and operations rows, notice line, unselected prompt, unknown, gone or unavailable explanation | Select area, open document (decision rows: open decision), refresh, Back to area |

UC-read-area-status (new, `docs/usecases/viewer/`): actor Developer reading repository. Main scenario: 1. the reader
opens Areas and sees the area list; 2. the reader selects an area; 3. the viewer shows its summary, capabilities with
rule counts by status, other documents, related decisions and operations guides; 4. the reader opens a listed
document; 5. the reader returns to the area. Extensions: 1a the repository has no area: the list says so; 1b the area
status is unavailable (no `devkit-docs`, refused index): the tab shows the cause, and for a missing extra how to
install it, and the other tabs stay usable; 3a the area is no longer known: the error names the area and Refresh
reloads the list and leaves no area selected; *a the repository changes: pending reads are cancelled and step 1
resumes.

## 6. Carried Planning decisions

- Data path (q1 option d, by the user): `devkit-docs` as the optional extra `devkit-viewer[docs]`, imported lazily by
  the two area endpoints; the base wheel stays harness-free; `ADR-viewer-area-status-data-path`.
- Screen (q2 candidate a, by the user): the Areas tab.
- Opt-in layers stay out of the viewer: the no-Git rule and the 11 s evidence cost decide it.
- One shared serializer plus a parity test pins drift; one area-list function serves the endpoint and the
  `DOCS_AREA_UNKNOWN` fix; a read-only index load keeps the GET-only, no-write contract.
- A `viewer-docs` release variant gives a released install a working command; the extra pins `devkit-docs` exactly,
  so `devkit-viewer` is re-versioned with `devkit-docs`.
- Later rollup layers add their key in `AreaRollup.to_dict`; the endpoint answers it `null` and the view ignores it.
