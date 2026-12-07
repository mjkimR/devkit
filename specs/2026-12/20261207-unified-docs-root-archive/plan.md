---
id: PLAN-unified-docs-root-archive
spec: SPEC-unified-docs-root-archive
---

# Technical Plan: `SPEC-unified-docs-root-archive` Unify archives at each docs root

## 1. Constitution & Invariant Review

- `ADR-docs-root-archive-placement` and `ADR-archive-moves-by-author` are accepted and govern this plan. The first supersedes in part `ADR-roadmap-and-milestones-ledger`, `ADR-namespace-milestone-roots` and `ADR-viewer-namespace-roadmap-discovery`; each gains a "Superseded in part" pointer repeating the superseding statement, with no rewording of its decision.
- `CAP-DOCS-document-model#historical-documents` keeps its clause that done and dropped milestones are checked only when explicitly targeted. The milestone placement and duplicate-ID errors are an exception decided by `ADR-docs-root-archive-placement`, written as CAP-GOV-spec-rules `#milestone-placement-errors`, of the same shape as the `RULE-spec-lifecycle` exception.
- `CAP-GOV-spec-rules` Scope Excluded ("no fix ever moves or renames a file") stays. Placement errors are non-fixable.
- `ARCH-05-2-components`: the new helper is a `models` module of the `documents` feature of `devkit-docs`. `governance` already depends on `documents`, and `devkit-spec` already imports `devkit_docs.features.documents`; no feature edge is added. The viewer frontend keeps its own copy of the layout projection (`identity.ts` states it is a core-owned layout projection only).
- No other invariant changes.

## 2. Architecture Overview & Impact

| Component | Change | Wave |
| --- | --- | --- |
| `devkit_docs.features.documents.models.archive` (new) | Archivable directories from the kind table, `logical_path`, `archive_counterpart`, `archive_root` | 1 |
| `devkit_docs.features.documents.services.namespaces.living_path` | Maps the logical path by default; `logical=False` keeps the archive segment for the milestone placement predicate | 1 |
| `RULE-id-convention` (`id_convention.py`, `role_artifacts.py`) | Scans `<docs-root>/_archive/<directory>/`, checks each file by its logical layout, reports placement by status and documents outside the archivable directories | 2 |
| `RULE-spec-format` (`spec_format.py`) | Scans the archive of every docs root with the checks of the logical directory | 2 |
| Entrypoint eligibility, `RULE-code-entrypoints`, `RULE-traceability-link` | Follow `living_path`, so they judge the logical path with no code change beyond documentation and tests | 2 |
| `devkit spec entrypoints derive` (`derive.py`) | Binds the counterpart of a missing target, once per bundle | 2 |
| Viewer classifiers (`identity.ts`, `documents.ts`) | `localDocsPath` returns the logical path; `bookGroup` uses it | 2 |
| Guidance (`living-spec-writing.md`, READMEs) | Retirement moves the document into the archive | 2 |
| Milestone predicate, `RULE-id-convention` milestone targets, index history marker, proposal roadmap reader, both viewer roadmap readers, milestone template, guides, Backlog guidance, roadmap README, viewer reference, Living Spec milestone sections, the ten renames | Docs-root milestone archive with legacy discovery, in one migration commit | 3 |

The index walk, ID derivation and namespace resolution do not change: `DocumentIndex.load` already walks `docs/` recursively, kind comes from the ID prefix and the namespace from the physical docs root.

## 3. Component & Interface Design

```text
physical path ──logical_path──► logical path ──namespace map──► living path (docs/<directory>/...)
     │                                                                 │
     └── reads, returned paths, findings, viewer blobs                └── kind, area, bundle, grammar, entrypoints
```

```python
# devkit_docs/features/documents/models/archive.py
ARCHIVE = "_archive"

def archivable_directories() -> tuple[str, ...]:
    """The Living Spec kind directories and the milestone directory, in kind-table order."""

def archive_root(path: str) -> str | None:
    """The docs root (``docs`` or ``docs/packages/<name>``) whose archive holds ``path`` in an archivable directory;
    ``None`` otherwise."""

def logical_path(path: str) -> str:
    """``<root>/_archive/<directory>/<rest>`` as ``<root>/<directory>/<rest>`` for an archivable ``<directory>``;
    every other path unchanged. ``<root>`` is ``docs`` or any ``docs/packages/<name>``."""

def archive_counterpart(path: str) -> str | None:
    """The path across the archive boundary: the logical path of an archived path, or the archived path of a path
    under ``<root>/<directory>/`` for an archivable directory; ``None`` for any other path."""

# devkit_docs/features/documents/services/namespaces.py
def living_path(path: str, *, namespaces: Sequence[Namespace] | None, logical: bool = True) -> str: ...

# devkit_docs/features/documents/models/milestones.py (migration commit)
def milestone_path_valid(path: str, status: str | None = None, *, legacy: bool = False) -> bool:
    """Layout: ``docs/roadmap/MS-<slug>.md`` or ``docs/_archive/roadmap/MS-<slug>.md`` (a namespace-mapped path);
    placement: archived exactly when done or dropped. ``legacy`` also accepts ``docs/roadmap/_archive/MS-<slug>.md``
    for a done or dropped milestone, for readers that discover the legacy archive."""
```

The TypeScript projection mirrors `logical_path` in `localDocsPath`: strip `docs/packages/<name>/`, then a leading `docs/_archive/` before one of the eight directories.

### RULE-id-convention

- `_targets` adds `<docs-root>/_archive/<directory>` beside `<docs-root>/<directory>` for each Living Spec row, for Markdown and for binary role support. Each target keeps its physical `path`; the grammar reads `living_path`.
- A new non-fixable *placement* finding is attached to a Living Spec target in addition to its other findings:
  - status `retired` (trimmed, lower-cased) outside the archive: expected `<docs-root>/_archive/<directory>/<remainder>`;
  - status `planned` or `active` inside the archive: expected `<docs-root>/<directory>/<remainder>`.
  A design bundle is judged by its anchor; its support files follow the anchor's location.
- Every indexed document under `<docs-root>/_archive/` whose next segment is not an archivable directory, and every milestone under an archive that is planned or active, is reported as misplaced (`#archive-directories`, `#current-placement`).
- Migration commit: milestone targets come from `<docs-root>/roadmap/`, `<docs-root>/roadmap/_archive/` and `<docs-root>/_archive/roadmap/`. A done or dropped milestone outside `<docs-root>/_archive/roadmap/` is reported with remediation `<docs-root>/_archive/roadmap/MS-<slug>.md`. Placement and duplicate-ID findings of a milestone are reported whenever the file is among the run's targets, even when it is historical; its other findings keep the explicit-targeting clause.

### Derive

For a target that is not an indexed document, derive tries `archive_counterpart(file)`. When the counterpart is indexed, the target binds it. The bundle's seen set holds bound document paths, so a legacy and an archived entry for one document bind it once. Eligibility uses `entrypoint_bearing` on the written path, which judges the logical path either way.

### Index history marker (migration commit)

`is_historical_path` keeps the three-segment prefix only for completed spec bundle files. A done or dropped milestone marks only its own path, so a neighbouring active milestone and a namespace root stay current.

## 4. Storage & State Management

- No persisted format changes. `reconcile.md` keeps `file` as written; no `id` is added.
- The ten milestone files move by `git mv` with identical content. `docs/roadmap/_archive/` is removed.

## 5. Error Handling & Edge Cases

- `docs/_archive/packages/<name>/...`, `docs/_archive/decisions/...` and other non-archivable directories keep their physical path as logical path, so they never map into a namespace or a kind directory; `RULE-id-convention` reports them as misplaced.
- A legacy `<docs-root>/roadmap/_archive/` stays its own logical path; readers still discover it and the rule reports it.
- A path in both places (counterparts both present) is a duplicate ID, which `RULE-id-convention` already reports. Derive then binds the target as written.
- `git mv` collisions are the author's destination check (`ADR-archive-moves-by-author`); no code handles them.
- Responsibility assessment: designs, domain and operations documents need no change. No formal design, domain model or operations runbook in `docs/` describes the archive layout (`rg -l _archive docs/designs docs/domain docs/operations` finds none). The layout contract lives in `CAP-DOCS-document-model`.

## 6. Verification & Test Plan

| AC | Verification |
| --- | --- |
| AC-01 | `packages/devkit-docs/tests/unit/features/documents/test_archive.py` |
| AC-02 | `packages/devkit-docs/tests/integration/features/documents/test_archive_identity.py` (resolve, rule lookup, `RULE-document-reference`) |
| AC-03, AC-04, AC-05 | `id_convention/tests/test_rule.py`, `spec_format/tests/test_rule.py` fixtures at `docs/` and a registered namespace |
| AC-06 | `code_entrypoints/tests/test_rule.py`; `entrypoint_bearing` cases in `tests/integration/features/documents/test_formal_kinds.py` |
| AC-07 | `packages/devkit-spec/tests/integration/features/entrypoints/test_derive.py` |
| AC-08 | `frontend/src/api/layout.test.ts`, `frontend/src/features/document/formal.test.ts` |
| AC-09 | `id_convention/tests/test_rule.py`, `tests/integration/features/documents/test_milestones.py`, `test_terminal_history.py` |
| AC-10 | `test_worktree.py`, `test_namespace_roadmap.py`, `milestones.test.ts`, `packages/devkit-spec/tests/integration/features/proposals/test_roadmap.py` |
| AC-11 | `git diff --find-renames=100% --name-status <parent> <migration> -- docs/roadmap docs/_archive`; `uv run devkit rules check` on the migrated checkout |
| AC-12 | `packages/devkit-spec/tests/integration/bundles/spec/test_milestone_archive_guidance.py`; review of `living-spec-writing.md` |

Commands: `just lint`, pyright on the touched packages, `just test-affected --base 25b696c7e` (with its `mode=full` fallback), the printed `[FRONTEND_CHECK: ...]` command, `bash scripts/viewer.sh check` and `test`, `uv run devkit rules check`, `uv run devkit generated check` (regenerating `viewer-assets` when stale) and `uv run devkit sync --check`.
