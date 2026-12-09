---
reconcile_id: REC-viewer-area-status-view
status: resolved
targets:
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    resolution: modified
  - file: docs/usecases/viewer/UC-read-area-status.md
    resolution: modified
  - file: docs/ux/viewer/UX-area-status.md
    resolution: modified
  - file: docs/steering/ux-objects.md
    resolution: modified
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-07-deployment.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-viewer-area-status-data-path.md
    resolution: modified
  - file: docs/development/reference/viewer.md
    resolution: modified
formal_docs:
  design: "none: no persisted format, identity derivation or mechanism a design owns; the area object is CAP-DOCS-document-lookup's and the endpoints are listed in CAP-VIEW-repository-viewer section 2"
  domain: "none: no domain term is introduced or renamed; area, capability and rollup already carry their meaning in CAP-DOCS-document-lookup"
  operations: "none: no operating procedure changes; the install forms live in ARCH-07-deployment section 1.1 and the devkit-viewer README"
---

# Reconcile: `SPEC-viewer-area-status-view`

## Living Spec reflection

- `CAP-VIEW-repository-viewer`: `usecases` adds `UC-read-area-status`; the lead names
  `ADR-viewer-area-status-data-path`; §2 adds the `areas` and `area` endpoint rows and the codes
  `VIEWER_AREA_INVALID` (400), `DOCS_AREA_UNKNOWN` (404) and `VIEWER_AREA_UNAVAILABLE` (500); §4 adds the Areas tab
  and narrows the browser-parsing paragraph; new §4.6 with the current rules `area-rollup-endpoint`, `area-list`,
  `default-layer-only`, `area-reads-write-nothing`, `area-name-required`, `unknown-area`, `area-unavailable`,
  `area-view`, `unrequested-layers-hidden`, `area-navigation`, `area-freshness` and `area-disposal`, each with its
  check; §6 **One data source** keeps its name and bullet form and lists `areas()` and `area(name)`.
  The target-docs draft of rule 12 (**One data source with areas**, a `[planned]` `Replaces` rule) is delivered as the
  rewritten current bullet, since the change lands; no planned marker remains. Rule 8 states the count sources after
  review-01 (Summary lists values; list sections take `caps`, `docs`, `adrs`, `ops` from the summary).
  Rule 12 (`area-disposal`) is added beyond the drafts to own `UC-read-area-status` *a and AC-18.
- `UC-read-area-status` (new) and `UX-area-status` (new) carry the Screens section of `spec.md` with the folded
  ux-review-01 findings; `UX-area-status` §2 states the Summary heading per review-01. UC step 4 cites
  `UX-area-status` only (the Open document row targets `UX-browse-formal-documents`), so `UX-browse-formal-documents`
  is unchanged. `docs/steering/ux-objects.md` adds the Area rollup row and names area rollups in its summary.
- `ARCH-05-1-containers` §2.6 and diagram, `ARCH-05-2-components` diagram, `ARCH-07-deployment` §1.1 (Git example and
  the `viewer-docs` variant) follow target-docs §3. `.devkit/architecture.toml` (no document) declares the dependency,
  feature edge and public module.
- `ADR-viewer-area-status-data-path`: reference repair only; the plain "(planned)" traces become backticked traces to
  `CAP-VIEW-repository-viewer#area-rollup-endpoint`, `CAP-VIEW-repository-viewer` §4.6, `ARCH-05-1-containers` §2.6
  and `ARCH-07-deployment` §1.1, and its Confirmation cites §4.6 without "planned". The "Superseded in part by" lines
  of `ADR-internal-repository-viewer` and `ADR-viewer-reduction` were written correctly at handoff and are unchanged.
- `docs/development/reference/viewer.md`: endpoint lines, codes and an Areas paragraph. Package guides
  `packages/devkit-viewer/README.md` and `packages/devkit-viewer/frontend/README.md` follow.

## Planned direction

The targets hold no other `[planned]` rule or `status: planned` document this change delivers. `ADR-viewer-reduction`'s
follow-up condition is recorded as met by `ADR-viewer-area-status-data-path`; no document change is needed for it.

## Unaffected

- `CAP-DOCS-document-lookup` §3.8-3.9: the CLI output is byte-identical (`test_area_shared.py`); its rules and JSON keys
  stay with `SPEC-area-status-rollup-and-adr-traces` and `SPEC-area-blockers-overlay`. The rollup module
  `devkit_docs.features.evidence.usecases.area` becomes a declared public module (`.devkit/architecture.toml`) consumed by
  the viewer's `browse` feature through `AreaRollup.to_dict`, `area_names`, `AreaListUseCase` and `read_only`; that
  surface is stated in `ARCH-05-2-components` §1.1 beside the other cross-package public use cases, and the viewer's
  parity and no-write tests pin it. `read_only` passes a reader to the index load, which by `CAP-DOCS-document-model`
  §3.4 never writes the parse memo. `docs/capabilities/documents/` stays out of this change's scope.
- `ADR-viewer-without-harness-dependency`: the base wheel's requirements are unchanged (`test_imports.py`).
- `UC-read-formal-document` and `UX-browse-formal-documents`: the Files reading flow is unchanged; the Back to area
  control appears only after an Areas open.

## Deferred work and source feedback

None: no requirement is deferred and the spec carries no source feedback.

## Entrypoints

`devkit spec entrypoints derive` offered the task boundaries for `CAP-VIEW-repository-viewer` and
`UC-read-area-status`; none is applied. The capability's entrypoints (`packages/devkit-viewer/src/devkit_viewer/`,
`packages/devkit-viewer/frontend/src/`) already contain the viewer changes, the devkit-docs evidence feature belongs to
`CAP-DOCS-document-lookup`, and tests, READMEs, the lock and release scripts are not doorway files. The use case
declares its two doorways, `packages/devkit-viewer/frontend/src/features/areas/` and
`packages/devkit-viewer/src/devkit_viewer/features/browse/usecases/area.py`.
