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
  - file: docs/steering/ux-objects.md
  - file: docs/development/reference/viewer.md
---

# [Blueprint] PROP-viewer-area-status-view: Target Living Spec Structure for Viewer Area Status View

This document defines the target blueprint of the Living Spec changes proposal PROP-viewer-area-status-view makes if
it is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during
implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md
targets.

Drafts below assume the recommended answers of worker questions q1 (in-process data path) and q2 (an Areas tab);
the fold of the answers adjusts them.

---

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-VIEW-repository-viewer`

Frontmatter: `usecases` adds UC-read-area-status; `entrypoints` unchanged.

Section 2 endpoint table: add two rows.

| Endpoint (`GET`) | Answer |
| --- | --- |
| `/api/repos/<id>/areas?scope=` | `{"areas": ["<area>"]}`: distinct frontmatter areas of the scope's current documents, lower-cased, sorted |
| `/api/repos/<id>/area?name=<AREA>&scope=` | the object `devkit docs area <AREA> --format json` prints for that scope |

Section 2 error list: add `DOCS_AREA_UNKNOWN` with `404` and `VIEWER_AREA_UNAVAILABLE` with `500`.

Section 4 tab list: add **Areas** (view id `areas`): the capability areas of the registered working tree and the
selected area's status (§4.6). The paragraph "Documents are parsed in the browser, so the server never runs a
repository's own devkit ..." becomes: documents are parsed in the browser, except the area status of §4.6, which the
server computes with the viewer's own `devkit-docs`; the server never runs a repository's own devkit, and the other
tabs read repositories pinning different `devkit-docs` versions.

New section **4.6 Area status**:

1. **Area rollup endpoint**: WHEN `/api/repos/<id>/area?name=<AREA>&scope=<scope>` is requested, the viewer MUST
   answer the object `devkit docs area <AREA> --format json` prints for that repository's working tree and scope,
   computed on that request.
2. **Area scope**: the area endpoints MUST read every namespace for `scope=all`, the global documents for
   `scope=global` or an empty scope, and the named namespace with the global documents for any other value.
3. **Default layer only**: WHEN the viewer computes an area rollup, it MUST request no evidence, no active work and no
   other opt-in layer, and MUST NOT start Git or another process.
4. **Area list**: WHEN `/api/repos/<id>/areas?scope=<scope>` is requested, the viewer MUST answer the distinct
   frontmatter areas of the scope's current indexed documents, lower-cased and sorted.
5. **Unknown area**: IF no indexed document of the scope carries the requested area, THEN the area endpoint MUST
   answer `404` with code `DOCS_AREA_UNKNOWN` and the rollup's message.
6. **Area unavailable**: IF the viewer cannot read the document index of the repository, THEN the area endpoints MUST
   answer `500` with code `VIEWER_AREA_UNAVAILABLE` and the cause, and the other endpoints MUST answer as before.
7. **Area view**: WHEN an area is selected in the Areas tab, the page MUST show the endpoint's summary, capability
   rows, other documents, related decisions with their trace counts, operations guides and notices, and MUST NOT
   compute a count itself.
8. **Unrequested layers hidden**: the Areas tab MUST show no column or value for `linked`, `unlinked` or
   `active_work` and MUST ignore a key of the area object it does not know.
9. **Area navigation**: WHEN a row of the area status is selected, the page MUST open that document by its path in
   Files, and Back MUST return to the same area.
10. **Area freshness**: WHEN an area is selected or Refresh is selected, the page MUST request the area endpoint
    again; the viewer MUST keep no area list or area rollup cache.

Section 6: the **One data source** rule changes:

11. **One data source with areas**: [planned] Replaces **One data source**. The page MUST read through one
    `RepositoryDataSource`, the local HTTP API of §2, whose members are all required: `info`, `tree(path)`,
    `treeRecursive(path)`, `blob(path)`, `dashboardList(section)`, `areas(scope)` and `area(name, scope)`, each taking
    an `AbortSignal`. It has no `refs` member and no `ref` argument, and the frontend keeps no discovery path for a
    source without these members.

(Section 6 rules are bullets with bold names today; Development keeps the existing bullet form and the replaced
rule's name when it lands, per `capability-writing`.)

---

## 2. Use Cases Plan (docs/usecases/)

New `docs/usecases/viewer/UC-read-area-status.md`, UC-read-area-status, "Read a capability area's status":

- Actor: Developer reading repository. Capabilities: `CAP-VIEW-repository-viewer`.
- Main scenario: 1. the reader opens Areas and sees the area list for the selected scope; 2. the reader selects an
  area; 3. the viewer shows its summary, capabilities with rule counts by status, other documents, related decisions
  and operations guides; 4. the reader opens a listed document; 5. the reader returns to the area.
- Extensions: 1a the scope has no area: the list says so and the scope selector stays available; 3a the area is no
  longer known (documents changed since the list loaded): the error names the area and the list reloads; 3b the index
  cannot be read: the error shows the cause and Refresh retries; *a the repository changes: pending reads are
  cancelled and step 1 resumes.

---

## 3. Architecture Plan (docs/architecture/)

- `ARCH-05-1-containers` §2.6 Dependencies: add `devkit-docs`; replace "it has no dependency on `devkit-docs` or
  `devkit-spec` code, since the page parses the documents itself" with: it uses the `devkit-docs` area rollup for the
  area status and no `devkit-spec` code; the page parses every other document itself. Contracts: add the data-path
  ADR (PADR of this proposal).
- `ARCH-05-2-components` diagram: add `Viewer --> Docs`.

---

## 4. Decisions Plan (docs/decisions/)

- One PADR (written when q1 folds): the viewer computes the area status in process with `devkit-docs`, and the
  `ADR-viewer-reduction` follow-up condition is met by the owner's recurring area-status reading task (by: user).
  Decision Outcome: "Supersedes in part `ADR-internal-repository-viewer`: the viewer needs no `devkit-docs` code."
- `ADR-internal-repository-viewer`: one line at the affected statement, "Superseded in part by `ADR-<new>`: the viewer
  needs no `devkit-docs` code (the area status uses it)."

---

## 5. Screens (docs/ux/)

New `docs/ux/viewer/UX-area-status.md`, UX-area-status, element `screen`, usecases UC-read-area-status, capabilities
`CAP-VIEW-repository-viewer`. Existing viewer component and styles own visual treatment. Two contrasting candidates
for the arrangement (worker question q2):

### Candidate a (recommended): Areas tab

- **Purpose**: read one area's status and open its documents.
- **Content**: the primary region is the selected area's status; secondary navigation is the area list with the scope
  selector, as in Proposals and Specs.
  - Scope selector: All, Global or a namespace with Global.
  - Area list: each area name; the selected one marked.
  - Area summary: capabilities by status, rules with planned and partial counts, documents, decisions, operations
    guides.
  - Capability rows: full ID, status, rules, planned, partial, entrypoints.
  - Other documents: full ID, kind, status.
  - Related decisions: full ID, traces, planned traces, stale traces.
  - Operations guides: full ID, status.
  - Notices: one line each, when present.
- **States**: loading (list or rollup progress; scope and tabs stay available); populated; empty (the scope has no
  area: change scope); error (unknown area or index unreadable: the cause, Refresh retries, list stays).
- **Interactions**: select area (UC-read-area-status 2, populated to loading); rollup shown (3, loading to
  populated); open document (4, target `UX-browse-formal-documents`); Back (5, back); change scope (1, populated to
  loading); Refresh (3b, error to loading); repository change (*a).

### Candidate b: area status reached from documents

- No new tab. A document header in Files shows its frontmatter `area` as a link; following it opens the area status
  as the primary region with Back to the document; the Dashboard gains no entry.
- Same content and states as a, without the area list and scope selector (the scope is the document's namespace).
- Cost: an area is reachable only from a document of that area; there is no overview of areas.

### Register row (`docs/steering/ux-objects.md`)

| Object | Role | Representations | Calls to action |
| --- | --- | --- | --- |
| Area rollup | Developer reading repository | Area list entry, summary counts, capability, document, decision and operations rows, notice line, unknown or unavailable explanation | Select area, change scope, open document, refresh, Back |

---

## 6. Reference and package guide

- `docs/development/reference/viewer.md`: the two endpoint lines.
- `packages/devkit-viewer/README.md`: the Areas tab and the `devkit-docs` dependency.
