---
id: PLAN-active-work-cli-overlay
spec: SPEC-active-work-cli-overlay
---

# Technical Plan: `SPEC-active-work-cli-overlay` Compute active proposal and spec overlays in devkit docs lookup

## 1. Constitution & Invariant Review

`ADR-active-work-overlay` is accepted and records the decision; `ADR-rule-show` already carries its "Superseded in
part by" line. No new ADR is needed.

`ARCH-05-2-components`: the contract lives in `devkit_docs.features.documents` (exported from its `__init__`, which
`evidence` already imports), the provider in `devkit_spec.features.scope`, which already depends on
`devkit_docs.features.documents`, `policy` and `proposals`. No `feature_dependencies` edge, `public_modules` entry or
`usecase_exceptions` entry changes, so `.devkit/architecture.toml` stays unchanged. No devkit-docs module imports
devkit-spec. `ARCH-08-1-agent-output`: two sentinel kinds (`[DOCUMENT_SHOW: ...]`, `[ACTIVE_WORK: ...]`), a widened
summary, one new `NOTICE` code (`DOCS_ACTIVE_WORK_PARTIAL`) and the widened `DOCS_OVERLAY_FAILED` warning.

## 2. Architecture Overview & Impact

- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-active-work-cli-overlay-target` (Living Spec targets for this plan and reconcile.md)

| Component | Change |
| --- | --- |
| `devkit_docs/base/errors.py` | `ActiveWorkPartialNotice` (`DOCS_ACTIVE_WORK_PARTIAL`, `NOTICE`); `OverlayFailedWarning` fix names both groups. |
| `features/documents/models/active_work.py` | `WorkItem`, `ActiveWork`, `provider_result` validation of a provider's mapping. |
| `features/documents/services/active_work.py` | `ACTIVE_WORK_GROUP`, `collect_active_work(index)`: calls providers through `call_extensions`, matches exact indexed paths, orders and dedupes, returns items per document ID and notices. |
| `features/documents/__init__.py` | Exports the contract. |
| `features/documents/usecases/browse.py`, `cli/commands.py` | `list --active-work`: filter before paging, `active_work=` field, JSON items, repeated in paging commands. |
| `features/evidence/usecases/show.py`, `cli/show.py` | Document arguments, collection only for rules, `[DOCUMENT_SHOW: ...]`, `[ACTIVE_WORK: ...]`, widened summary and JSON. |
| `devkit_spec/features/scope/services/active_work.py` | The provider: checkout units from the given documents, local `plan-*`/`dev-*` tips through `TreeReader`, source order per slug, 5-second `Deadline`. |
| `devkit_spec/features/scope/services/declarations.py` | `declared_targets` public helper over `_targets` (waived and invalid entries left out). |
| `packages/devkit-spec/pyproject.toml` | `[project.entry-points."devkit.docs.active_work"] spec = ...`. |

`uv.lock` records no entry points, so no lock refresh is needed.

### Planned Boundaries:
- `docs/capabilities/documents/CAP-DOCS-document-lookup.md`
- `docs/capabilities/documents/CAP-DOCS-contract-evidence.md`
- `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`
- `docs/capabilities/delivery/CAP-DLV-spec-bundles.md`
- `docs/architecture/ARCH-04-1-ecosystem-boundaries.md`
- `docs/architecture/ARCH-05-2-components.md`
- `docs/decisions/`
- `packages/devkit-docs/README.md`
- `packages/devkit-docs/src/devkit_docs/base/errors.py`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/src/devkit_docs/features/evidence/`
- `packages/devkit-docs/tests/`
- `packages/devkit-spec/pyproject.toml`
- `packages/devkit-spec/src/devkit_spec/features/scope/`
- `packages/devkit-spec/tests/`

### Excluded Boundaries:
- `specs/` outside this unit, `docs/proposals/`, `docs/roadmap/`, `.github/`
- `.devkit/architecture.toml` (no edge change needed)
- Evidence source collection (`PROP-external-evidence-source-scoping`)

## 3. Component & Interface Design

```python
# devkit_docs.features.documents
ACTIVE_WORK_GROUP = "devkit.docs.active_work"
# provider(root: Path, documents: Sequence[Document]) -> Mapping:
#   {"items": [{"id", "kind": "proposal"|"spec", "status", "ref": str|None,
#               "paths": [{"path", "via": "targets"|"reconcile"|"owns"}]}],
#    "skipped": [{"source", "reason"}]}
@dataclass(frozen=True)
class WorkItem: id: str; kind: str; status: str; ref: str | None; via: str
@dataclass(frozen=True)
class ActiveWork: items: Mapping[str, tuple[WorkItem, ...]]; notices: tuple[AdvisoryError, ...]
def collect_active_work(index: DocumentIndex) -> ActiveWork
```

```text
[DOCUMENT_SHOW: <document ID> kind= status= path= title=] (alias= when given)
[ACTIVE_WORK: <document ID> work= kind=proposal|spec status= ref=<branch|-> via=targets|reconcile|owns]
[RULE_SHOW: rules=<n> documents=<n> collected=<n|-> head=<commit|->]
```

## 4. Error Handling & Edge Cases

- A provider that fails to load, raises or returns a malformed result is left out whole with `DOCS_OVERLAY_FAILED`
  (`extension: <name>`); `call_extensions` isolates `SystemExit` and a failed discovery too.
- The provider never raises for a Git problem: outside Git it reads the checkout only; an unreadable branch, a slug with
  several units, or the expired 5-second budget are skipped sources.
- The provider reads Git with `GIT_OPTIONAL_LOCKS=0` through `collection_git.git`, so no lookup writes the index.

## 5. Verification & Test Plan

| Scenario | Tests |
| --- | --- |
| AC-01 to AC-05 | `packages/devkit-docs/tests/integration/features/evidence/test_show_active_work.py`, `packages/devkit-docs/tests/integration/features/evidence/test_show.py` |
| AC-04, AC-05 (contract) | `packages/devkit-docs/tests/unit/features/documents/test_active_work.py` |
| AC-06 | `packages/devkit-docs/tests/integration/features/documents/test_list_active_work.py` |
| AC-07 to AC-10 | `packages/devkit-spec/tests/integration/features/scope/test_active_work.py` |
| AC-11 | `uv run devkit rules check specs/2026-12/20261207-active-work-cli-overlay` and the touched documents |

Checks: `just lint`, type checks, `just test-affected`.

Before/after measurement against the recorded Planning baseline (`PROP-active-work-cli-overlay-target`, Before and
after table): `devkit docs show CAP-DOCS-document-lookup` returned `ARGUMENT_INVALID`; after the change it is a
document lookup listing the active work on this repository, timed on the head.
