---
reconcile_id: REC-viewer-reduction
status: resolved
targets:
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/usecases/viewer/UC-read-formal-document.md
    resolution: modified
  - file: docs/_archive/usecases/viewer/UC-read-decision-supersession.md
    resolution: modified
  - file: docs/ux/viewer/UX-browse-formal-documents.md
    resolution: modified
  - file: docs/_archive/ux/viewer/UX-decision-supersession.md
    resolution: modified
  - file: docs/_archive/ux/viewer/UX-view-decision.md
    resolution: modified
  - file: docs/steering/ux-objects.md
    resolution: modified
  - file: docs/decisions/2026-12/20261208-viewer-reduction.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-viewer-indexed-decision-supersession.md
    resolution: modified
  - file: docs/decisions/2026-11/20261116-internal-repository-viewer.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-release-handbook.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-living-spec-lifecycle-status.md
    resolution: modified
  - file: docs/development/reference/viewer.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: packages/devkit-viewer/README.md
    resolution: modified
  - file: packages/devkit-viewer/frontend/README.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document covers devkit-viewer; the change deletes viewer code and adds no persisted format, identity derivation or mechanism (PLAN-viewer-reduction section 5)"
  domain: "none: the glossary and domain documents name no viewer surface; no domain term was added, renamed or retired"
  operations: "none: no operations document covers the viewer; the command reference docs/development/reference/viewer.md is updated as a target"
---

# Reconciliation: `SPEC-viewer-reduction`

## Capability

`CAP-VIEW-repository-viewer` follows the code at the reviewed head:

- §2 lists the five kept endpoints; §2.1 (Planning sources) is deleted with codes `VIEWER_SOURCE_UNKNOWN` and
  `VIEWER_SOURCE_PATH_REFUSED`; `ref` and `source` are ignored (AC-01, `test_server.py`).
- §4 lists Read as the release handbook (view id `read`); §4.2 (Planning overlay) is deleted and its kept Card
  selection bullet moved to §4.1 (AC-02, `SddViewer.test.ts`).
- §4.3 is the handbook alone, with no book request or control (AC-03, `HandbookMode.test.ts`, `SddViewer.test.ts`).
- §4.4 (Decision supersession) is deleted; §4.5 drops `#search`, `#retirement` and `#direct-targets` and rewrites
  the remaining rules to Files and Proposals/Specs surfaces with their IDs kept; the document-index bullets (ID links,
  One index, Recursive scan) open §4.5 (AC-04, AC-05).
- §6 lists the five data-source members; §6.1 names section 4.5 (AC-02, AC-09).
- Retired rule IDs (spec Assumption 5): none remains in a current document, test tag or `CONTRACT_RULES` (`rg` over
  the repository excluding `specs/`, `docs/materials/` and `docs/_archive/`: no match).

No `[planned]` rule or `status: planned` document in the targets is delivered or affected by this change.

## Use cases, UX and steering

- `UC-read-formal-document` and `UX-browse-formal-documents` describe reading through Files and Proposals/Specs
  bundles; extension `2a` keeps the key the repository use-case parse test pins.
- `UC-read-decision-supersession`, `UX-decision-supersession` and `UX-view-decision` are `status: retired` and moved
  to `docs/_archive/` by `git mv` (old paths `docs/usecases/viewer/` and `docs/ux/viewer/`; no relative link crossed
  the move); the retired use case's obsolete `SupersessionSummary.svelte` entrypoint is removed.
- `docs/steering/ux-objects.md` drops the Supersession relation row, the book-only representations and the
  related-decision link of the Decision row (an ADR without formal context starts no index in Files).

## Decisions

- `ADR-viewer-reduction` (new) supersedes `ADR-viewer-indexed-decision-supersession` wholly (now `superseded` with
  `superseded_by`) and, in part, `ADR-internal-repository-viewer`, `ADR-release-handbook` and
  `ADR-living-spec-lifecycle-status`; each keeps its body and gains the exact "Superseded in part by" line. The
  retired `#retirement` trace in `ADR-living-spec-lifecycle-status` was removed (reference repair).

## Reference, architecture and READMEs

- `docs/development/reference/viewer.md`, `packages/devkit-viewer/README.md` and
  `packages/devkit-viewer/frontend/README.md` describe the kept tabs, API and five data-source members.
- `ARCH-05-1-containers` §2.6 lists the viewer's direct dependencies (`devkit-core`, `devkit-dist`,
  `devkit-advisory`, `devkit-agt`, `click`), matching `pyproject.toml` (AC-08).
- Root `README.md` names no removed viewer feature: unchanged.

## Entrypoints

`devkit spec entrypoints derive` was reviewed: `CAP-VIEW-repository-viewer` already names the package source and
frontend directories it owns; no entrypoint change.

## Deferred work and source feedback

- No source feedback was carried. V8 and X7 stay report-only (spec Decision 5).
- Observed: a Proposals/Specs request by ID resolves the document but selects no bundle (`KnowledgeViews.svelte`
  matches the bundle by the request text, not the resolved path); requests are paths in the kept UI, so it is
  unreachable today. Recorded as feedback in the worker envelope.
