---
id: PLAN-viewer-area-status-view
spec: SPEC-viewer-area-status-view
---

# Technical Plan: `SPEC-viewer-area-status-view` Viewer Area Status View

Target Docs Blueprint: `PROP-viewer-area-status-view-target` (Living Spec targets for this plan and reconcile.md).

## 1. Constitution & Invariant Review

- `ADR-internal-repository-viewer` ("the viewer needs no `devkit-docs` code") and `ADR-viewer-reduction` (five data
  source members) are superseded in part by the accepted `ADR-viewer-area-status-data-path`, promoted at handoff; its
  "Supersedes in part" sentences and the pointer lines on both ADRs are reference-repair only in this change.
- `ADR-viewer-without-harness-dependency` stays whole: the base wheel's `project.dependencies` gains nothing; only
  the optional extra `docs` names `devkit-docs` (AC-09).
- `CAP-VIEW-repository-viewer` §2 (no content request starts Git) and §3 (GET only, no endpoint writes) hold for the
  new endpoints: an in-process, default-layer rollup over a read-only index load (AC-04).
- `ARCH-05-2-components` layering: the HTTP adapter calls a viewer use case; the use case reaches the devkit-docs
  rollup through a declared public module and a declared feature edge; services and repositories import no use case.
- `CAP-DOCS-document-lookup` §3.8 and §3.9 (the `devkit docs area` contract) stay unchanged; the serializer move is
  internal (Non-Goal 4).

No new ADR is needed beyond `ADR-viewer-area-status-data-path`.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `devkit_docs.features.evidence.usecases.area` | `AreaRollup.to_dict()` owns the area object (every key the CLI prints, opt-in keys `null` when off); `area_names(documents)` is the one area list (historical included, case kept, sorted case-insensitively) used by the `DOCS_AREA_UNKNOWN` fix and `AreaListUseCase`; `AreaRollupUseCase.execute` and `AreaListUseCase.execute` take `read_only: bool = False`, which loads the index with a `read` function so the parse memo is read and never written. |
| `devkit_docs.features.evidence.cli.area` | JSON output prints `rollup.to_dict()`; text output unchanged. |
| `devkit_viewer.features.browse.usecases.area` (new) | `ListAreasUseCase` and `ReadAreaUseCase`; the only viewer module importing `devkit_docs`, inside `execute`; maps refusals to `ReadError`. |
| `devkit_viewer.features.browse.http.server` | Routes `areas` and `area` (query `name`) to the area use cases; other endpoints unchanged. |
| `devkit_viewer.features.browse.models.errors` | `area_invalid`, `area_unknown` and `area_unavailable` `ReadError` factories. |
| `packages/devkit-viewer/pyproject.toml` | `[project.optional-dependencies] docs = ["devkit-docs==<devkit-docs version>"]`, workspace source; `project.dependencies` unchanged. |
| `.devkit/architecture.toml` (orchestrator, before wave 2) | `devkit_viewer` `dependencies` adds `devkit_docs`; `feature_dependencies.browse` adds `devkit_docs.features.evidence`; `devkit_docs` `public_modules` adds `devkit_docs.features.evidence.usecases.area`. |
| `scripts/releases/install.py` | Variant `viewer-docs`: `{"devkit-viewer": {"docs"}}`. |
| Frontend (`packages/devkit-viewer/frontend/src/`) | `RepositoryDataSource` gains `areas(signal)` and `area(name, signal)`; a new `features/areas/` view (list, status sections, states); `SddViewer.svelte` adds view id `areas` and the Files "Back to area <name>" return; `NavigationRail.svelte` adds the Areas tab; new rule IDs declared in `vite.config.ts`; committed build regenerated. |

New dependency: `devkit-viewer[docs]` → `devkit-docs` (and through it `devkit-agt`), optional, for the area status only
(`ADR-viewer-area-status-data-path`).

## 3. Component & Interface Design

```mermaid
flowchart LR
  Page[Areas tab] -->|GET areas / area?name| Server[browse.http.server]
  Server --> UC[browse.usecases.area]
  UC -.->|lazy import, docs extra| Rollup[devkit_docs evidence: AreaRollupUseCase / AreaListUseCase]
  Rollup --> Index[DocumentIndex.load read-only]
  CLI[devkit docs area --format json] --> Rollup
  Rollup --> Dict[AreaRollup.to_dict]
```

Normative interfaces:

```python
# devkit_docs.features.evidence.usecases.area
def area_names(documents: Iterable[Document]) -> list[str]: ...
class AreaRollup:
    def to_dict(self) -> dict[str, object]: ...  # keys: area, summary, capabilities, documents, decisions,
                                                 # operations, blockers, notices
class AreaRollupUseCase(BaseUseCase):
    def execute(self, root: Path, area: str, *, with_evidence=False, active_work=False, blockers=False,
                namespace=None, all_namespaces=False, read_only=False) -> AreaRollup: ...
class AreaListUseCase(BaseUseCase):
    def execute(self, root: Path, *, namespace=None, all_namespaces=False, read_only=False) -> list[str]: ...
```

HTTP (both `GET`, JSON, `Cache-Control: no-store`):

| Endpoint | 200 | Errors |
| --- | --- | --- |
| `/api/repos/<id>/areas` | `{"areas": ["<area>", ...]}` | `500 VIEWER_AREA_UNAVAILABLE` |
| `/api/repos/<id>/area?name=<AREA>` | `AreaRollup.to_dict()` of the default-layer, all-namespace rollup | `400 VIEWER_AREA_INVALID`, `404 DOCS_AREA_UNKNOWN`, `500 VIEWER_AREA_UNAVAILABLE` |

Frontend data source:

```ts
areas(signal: AbortSignal): Promise<{ areas: string[] }>;
area(name: string, signal: AbortSignal): Promise<AreaRollup>; // rejects with AreaRequestError {status, code, message}
```

`AreaRollup` in TypeScript declares only the fields the view renders; unknown keys are ignored.

## 4. Storage & State Management

- No persisted format is added. The parse memo `.devkit/transient/docs/document-index.json` is read and never written
  by a viewer area request (`read_only=True` passes a strict UTF-8 `read` function to `DocumentIndex.load`).
- The page keeps the selected area name and the current answers in view state only; no list or rollup cache
  (AC-16). The Files return target holds the area name.
- The process-wide parse cache of devkit-docs is reused as for any in-process caller.

## 5. Error Handling & Edge Cases

- Missing or blank `name` → `400 VIEWER_AREA_INVALID` before any import.
- `AreaUnknownError` (`DOCS_AREA_UNKNOWN`) → `404` with its message.
- `ImportError` of `devkit_docs` or its requirements → `500 VIEWER_AREA_UNAVAILABLE`: "the area status needs the
  optional extra devkit-viewer[docs] (<cause>); install it with the viewer-docs release variant or
  `devkit-viewer[docs] @ git+...`, see the devkit-viewer README".
- Any other `AdvisoryError` from the load or selection (missing YAML binding, refused configuration) →
  `500 VIEWER_AREA_UNAVAILABLE` with `<message> (<CODE>)`.
- Concurrency: `ThreadingHTTPServer` runs each request on its own thread; each request builds its own index and
  rollup (AC-08).
- An area present in the list but gone at selection → `404 DOCS_AREA_UNKNOWN`; Refresh reloads the list and clears
  the selection with a gone-area note.
- Repository change aborts the pending `AbortSignal`; a late answer is dropped (AC-18).

## 6. Verification & Test Plan

| AC | Proof |
| --- | --- |
| AC-01 | `packages/devkit-docs/tests/integration/features/evidence/test_area.py`: pinned top-level and summary key sets with and without `--blockers`; `to_dict` equals CLI JSON |
| AC-02, AC-03, AC-05, AC-06, AC-08 | `packages/devkit-viewer/tests/integration/features/browse/test_area.py` (new, `pytest.importorskip("devkit_docs")`): parity with the CLI JSON on a fixture repository, list equality with the `DOCS_AREA_UNKNOWN` fix list, error codes, two concurrent requests |
| AC-04 | same file: subprocess start trapped during both requests; `.devkit/transient/` byte-identical with a stale memo and with none |
| AC-07 | same file: simulated failed import (monkeypatched import) and a refused load; `info`, `tree`, `blob` still `200` |
| AC-09 | `packages/devkit-viewer/tests/integration/test_imports.py`: `devkit_docs` admitted only in `features/browse/usecases/area.py`; pyproject check of `dependencies` and the `docs` extra pin; server import loads no `devkit_docs` |
| AC-10 | `packages/devkit/tests/integration/package/test_selective_releases.py`: `viewer-docs` closure includes `devkit-docs` and `devkit-agt`, `viewer` does not |
| AC-11 to AC-18 | Vitest: `frontend/src/api/repository.test.ts` and `frontend/src/features/areas/*.test.ts`, tagged with the new `CAP-VIEW-repository-viewer` §4.6 rule IDs |

Commands: `just lint-check`, `just check`, `just test-affected` (keeps its `mode=full` fallback), the frontend check
`just viewer install && just viewer lint && just viewer check && just viewer test && just viewer build`,
`uv run devkit generated check`, `uv run devkit rules check`, `uv run devkit sync --check`. Wave exits reuse the
same runs; the final wave runs the complete set.

Planned boundaries (from the handoff): `docs/capabilities/viewer/`, `docs/usecases/viewer/`, `docs/ux/viewer/`,
`docs/architecture/` (`ARCH-05-1-containers`, `ARCH-05-2-components`, `ARCH-07-deployment` only), `docs/decisions/` (reference repair only),
`docs/steering/ux-objects.md`, `docs/development/reference/viewer.md`, `packages/devkit-viewer/`, `scripts/releases/`,
`packages/devkit-docs/src/devkit_docs/features/evidence/` with its tests, `.devkit/architecture.toml`, `uv.lock`; the
release tests' mirror `packages/devkit/tests/integration/package/test_selective_releases.py` is a recorded scope
extension. Excluded: `docs/capabilities/documents/`.

Design, domain and operations impact: no design or domain document is affected (no persisted format, identity or
domain term is introduced: §4); no operations guide changes (no new procedure; installation forms live in
`ARCH-07-deployment` §1.1 and the viewer README).
