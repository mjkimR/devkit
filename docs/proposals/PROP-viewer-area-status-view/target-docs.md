---
id: PROP-viewer-area-status-view-target
title: Target Living Spec Structure for PROP-viewer-area-status-view
status: draft
proposal: PROP-viewer-area-status-view
created_at: 2026-12-09
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/decisions/2026-11/20261116-internal-repository-viewer.md
  - file: docs/decisions/2026-12/20261208-viewer-reduction.md
  - file: docs/steering/ux-objects.md
  - file: docs/development/reference/viewer.md
  - file: docs/architecture/ARCH-07-deployment.md
---

# [Blueprint] PROP-viewer-area-status-view: Target Living Spec Structure for Viewer Area Status View

This document defines the target blueprint of the Living Spec changes proposal PROP-viewer-area-status-view makes if
it is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during
implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md
targets.

Drafts below follow the user's answers: q1 option d (`devkit-docs` as the optional extra `devkit-viewer[docs]`,
imported lazily, `PADR-viewer-area-status-data-path`) and q2 candidate a (an Areas tab).

---

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-VIEW-repository-viewer`

Frontmatter: `usecases` adds UC-read-area-status; `entrypoints` unchanged.

Section 2 endpoint table: add two rows.

| Endpoint (`GET`) | Answer |
| --- | --- |
| `/api/repos/<id>/areas` | `{"areas": ["<area>"]}`: the areas the `DOCS_AREA_UNKNOWN` fix lists for every namespace |
| `/api/repos/<id>/area?name=<AREA>` | the object `devkit docs area <AREA> --all-namespaces --format json` prints |

Section 2 error list: add `VIEWER_AREA_INVALID` with `400`, `DOCS_AREA_UNKNOWN` with `404` and
`VIEWER_AREA_UNAVAILABLE` with `500`.

Section 4 tab list: add **Areas** (view id `areas`): the capability areas of the registered working tree and the
selected area's status (§4.6). The paragraph "Documents are parsed in the browser, so the server never runs a
repository's own devkit ..." becomes: documents are parsed in the browser, except the area status of §4.6, which the
server computes with the `devkit-docs` installed with the viewer; the server never runs a repository's own devkit, and
the other tabs read repositories pinning different `devkit-docs` versions. A repository pinning another version may
show area counts that differ from its own `devkit docs area`.

New section **4.6 Area status**:

1. **Area rollup endpoint**: WHEN `/api/repos/<id>/area?name=<AREA>` is requested, the viewer MUST answer the object
   `devkit docs area <AREA> --all-namespaces --format json` prints for that repository's working tree, computed on that
   request with the `devkit-docs` installed with the viewer.
2. **Area list**: WHEN `/api/repos/<id>/areas` is requested, the viewer MUST answer the areas the `DOCS_AREA_UNKNOWN`
   fix of `devkit docs area --all-namespaces` lists for that repository.
3. **Default layer only**: WHEN the viewer computes an area rollup or list, it MUST request no evidence, no active work
   and no other opt-in layer, and MUST NOT start Git or another process.
4. **Area reads write nothing**: WHEN an area endpoint answers, the viewer MUST NOT write a file, the document index
   parse memo included.
5. **Area name required**: IF the area endpoint is requested without a non-empty `name`, THEN it MUST answer `400`
   with code `VIEWER_AREA_INVALID`.
6. **Unknown area**: IF no indexed document of the repository carries the requested area, THEN the area endpoint MUST
   answer `404` with code `DOCS_AREA_UNKNOWN` and the rollup's message.
7. **Area unavailable**: IF the area rollup or list cannot be computed (`devkit-docs` is not installed, the YAML
   binding is missing or the document index load is refused), THEN the area endpoints MUST answer `500` with code
   `VIEWER_AREA_UNAVAILABLE` and a message naming the cause and its code; when the cause is the missing extra, the
   message names the extra `devkit-viewer[docs]`, the `viewer-docs` release variant and the viewer README. Every other
   endpoint MUST answer as before.
8. **Area view**: WHEN an area is selected in the Areas tab, the page MUST show the endpoint's summary, capability
   rows, other documents, related decisions with their trace counts, operations guides and notices, and MUST NOT
   compute a count itself.
9. **Unrequested layers hidden**: the Areas tab MUST show no column or value for `linked`, `unlinked` or
   `active_work` and MUST ignore a key it does not know at any level of the area object, the summary included.
10. **Area navigation**: WHEN a row's full ID is selected in the area status, the page MUST open that document by its
    path in Files with a Back control naming the area, and Back MUST return to the Areas tab with the same area
    selected and request it again.
11. **Area freshness**: WHEN an area is selected, the page MUST request the area endpoint again; WHEN Refresh is
    selected, it MUST request the area list and the selected area again, and IF the selected area is no longer listed,
    THEN no area is selected and the page says that area is gone. The viewer MUST keep no area list or area rollup
    cache.

Section 6: the **One data source** rule changes:

12. **One data source with areas**: [planned] Replaces **One data source**. The page MUST read through one
    `RepositoryDataSource`, the local HTTP API of §2, whose members are all required: `info`, `tree(path)`,
    `treeRecursive(path)`, `blob(path)`, `dashboardList(section)`, `areas()` and `area(name)`, each taking
    an `AbortSignal`. It has no `refs` member and no `ref` argument, and the frontend keeps no discovery path for a
    source without these members.

(Section 6 rules are bullets with bold names today; Development keeps the existing bullet form and the replaced
rule's name when it lands, per `capability-writing`.)

---

## 2. Use Cases Plan (docs/usecases/)

New `docs/usecases/viewer/UC-read-area-status.md`, UC-read-area-status, "Read a capability area's status":

- Actor: Developer reading repository. Capabilities: `CAP-VIEW-repository-viewer`.
- Main scenario: 1. the reader opens Areas and sees the area list; 2. the reader selects an area; 3. the viewer shows
  its summary, capabilities with rule counts by status, other documents, related decisions and operations guides;
  4. the reader opens a listed document; 5. the reader returns to the area.
- Extensions: 1a the repository has no area: the list says so; 1b the area status is unavailable (no `devkit-docs`,
  refused index): the tab shows the cause, and for a missing extra how to install it, and the other tabs stay usable;
  3a the area is no longer known (documents changed since the list loaded): the error names the area and Refresh
  reloads the list and leaves no area selected; *a the
  repository changes: pending reads are cancelled and step 1 resumes.

---

## 3. Architecture Plan (docs/architecture/)

- `ARCH-05-1-containers` §2.6 Dependencies: keep the required list; add the optional extra `docs` (`devkit-docs`),
  imported only by the area endpoints, for the area status; installing it brings `devkit-agt` with `devkit-docs`. Replace "it has no dependency on
  `devkit-docs` or `devkit-spec` code, since the page parses the documents itself" with: it uses the `devkit-docs`
  area rollup for the area status and no `devkit-spec` code; the page parses every other document itself. Contracts:
  add `PADR-viewer-area-status-data-path` (its ADR ID after handoff).
- `ARCH-05-1-containers` diagram: add `PkgViewer -.->|Optional docs extra| PkgDocs`.
- `ARCH-05-2-components` diagram: add `Viewer --> Docs`.
- `ARCH-07-deployment` §1.1: the release-notes variant list adds `viewer-docs` (the viewer with its `docs` extra), and
  the Git install example shows the `devkit-viewer[docs]` form.
- `.devkit/architecture.toml` (no document): `devkit_viewer` `dependencies` adds `devkit_docs`; the area use case is
  reached through the `evidence` feature's public API (a facade export or a `public_modules` entry); the `browse ->
  devkit_docs.features.evidence` feature edge and allowed import prefix.

---

## 4. Decisions Plan (docs/decisions/)

- `PADR-viewer-area-status-data-path` (in `decisions/` of this proposal; handoff promotes it): the viewer computes the
  area status in process with `devkit-docs` as an optional extra, read-only and without opt-in layers; the area status
  follows that version; the `ADR-viewer-reduction` follow-up condition is met by the owner's recurring area-status
  reading task.
- `ADR-internal-repository-viewer` gains, below its heading beside the existing pointer: "Superseded in part by `PADR-viewer-area-status-data-path`: the viewer needs no
  `devkit-docs` code; no other new runtime dependency is added."
- `ADR-viewer-reduction` gains, at its five-member data source statement: "Superseded in part by
  `PADR-viewer-area-status-data-path`: the page's one data source has the members `info`, `tree`, `treeRecursive`,
  `blob` and `dashboardList` only."
- `ADR-viewer-without-harness-dependency` is unchanged: the base wheel requires no harness package.
- Handoff promotes the PADR to its ADR ID; the two pointer lines name that ID.

---

## 5. Screens (docs/ux/)

New `docs/ux/viewer/UX-area-status.md`, UX-area-status, element `screen`, usecases UC-read-area-status, capabilities
`CAP-VIEW-repository-viewer`. Existing viewer component and styles own visual treatment. The user chose the Areas tab
arrangement (q2 a); the document-header alternative is dropped.

- **Purpose**: read one area's status and open its documents.
- **Content**: the primary region is the selected area's status; secondary navigation is the area list, as in
  Proposals and Specs. A tab-level Refresh sits above the primary region in every state but loading.
  - Area list: each area name; the selected one marked.
  - Primary region, in this order, each section headed by its label and count; an empty section reads "None":
    - Summary: Capabilities (`caps`), Active capabilities (`active`), Planned capabilities (`planned`), Planned rules
      (`planned_rules`), Partial rules (`partial_rules`), Documents (`docs`), Decisions (`adrs`), Operations guides
      (`ops`).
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

### Register row (`docs/steering/ux-objects.md`)

| Object | Role | Representations | Calls to action |
| --- | --- | --- | --- |
| Area rollup | Developer reading repository | Area list entry, summary counts, capability, document, decision and operations rows, notice line, unselected prompt, unknown, gone or unavailable explanation | Select area, open document (decision rows: open decision), refresh, Back to area |

---

## 6. Reference and package guide

- `docs/development/reference/viewer.md`: the two endpoint lines.
- `packages/devkit-viewer/README.md`: the Areas tab and the optional `docs` extra with its Git and `viewer-docs`
  release install forms.
