---
id: PLAN-volatile-remarks-store
spec: SPEC-volatile-remarks-store
---

# Technical Plan: `SPEC-volatile-remarks-store` Decoupled Volatile Remarks with Drift Signals

## 1. Constitution & Invariant Review

- `ADR-volatile-remark-store` (accepted at handoff) supersedes in part `ADR-area-rollup`: the no-new-edge clause no
  longer holds for the remark layer; the edge `devkit_docs.features.evidence` to `devkit_docs.features.remarks` is
  declared in `.devkit/architecture.toml`. The pointer line in `ADR-area-rollup` is already in place from the handoff
  and stays its only edit.
- `ADR-archive-moves-by-author` keeps its decision: the Living Spec registry stays read-only; remark files are not
  documents (`CAP-DOCS-document-model`, the **Index exclusions** rule replacing **Exclusions**).
- `ARCH-05-2-components`: the new feature has only the layers it needs (`models`, `repositories`, `services`,
  `usecases`, `cli`), exposed operations implement `BaseUseCase`, adapters call use cases; devkit-docs imports no
  devkit-spec module.
- `CAP-GOV-evaluation-lifecycle`: a hygiene extension never fails the run; `REMARK_SIGNAL` is a `NOTICE` and
  `REMARK_INVALID` a `WARNING` (exit `1` only under `--strict`, as every hygiene warning).
- No architecture `MUST` or capability rule changes beyond the drafted ones, so no further ADR is needed.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `devkit_docs.features.documents.repositories.index` | The walk and `files=` filter skip every path under `docs/remarks/` and `docs/packages/<any>/remarks/` (`in_remark_store`, exported from the feature). |
| `devkit_docs.features.documents.services.handoff` (new, public) | `handed_off(index, target) -> str | None`: the canonical `SPEC-<slug>` for a `PROP-<slug>` no document declares (moved from `RULE-document-reference`'s private `_handed_off`, unchanged behaviour). |
| `devkit_docs.features.governance.usecases.document_reference` | Calls `handed_off` instead of its private copy. |
| `devkit_docs.features.remarks` (new feature) | Remark model and file format, store (docs roots, scan, read, locked atomic writes), anchor digests, signals, use cases `add`, `list`, `renew`, the area read used by `evidence`, the hygiene extension, and the `devkit docs remarks` command group. Edges: `devkit_dist.features.project`, `devkit_docs.features.documents`. |
| `devkit_docs.features.evidence.usecases.area` / `cli.area` | `--with-remarks`: `AreaRollup.remarks` (`None` when off), summary `remarks`, `drifted`, `AREA_REMARK` lines, JSON keys assembled in `AreaRollup.to_dict`. New edge `evidence` to `remarks`. |
| `devkit_docs.cli` | Mounts the `remarks` group. |
| `packages/devkit-docs/pyproject.toml` | `devkit.hygiene` entry `docs-remarks = "devkit_docs.features.remarks.usecases.hygiene:remark_signals"`. |
| `.devkit/architecture.toml` | `remarks` feature, its two edges, the `evidence` edge and the public modules `documents.services.handoff` and `remarks.usecases.area`. |

No new third-party dependency; `uv.lock` does not change (entry points are not locked).

## 3. Component & Interface Design

```mermaid
graph LR
    CLI["devkit docs remarks add|list|renew"] --> UC["remarks.usecases"]
    Area["evidence.usecases.area (--with-remarks)"] --> Read["remarks.usecases.area"]
    Hyg["devkit.hygiene docs-remarks"] --> UC
    UC --> Store["remarks.repositories.store"]
    UC --> Sig["remarks.services.signals"]
    Sig --> Dig["remarks.services.digest"]
    Sig --> Idx["documents: DocumentIndex, handed_off"]
    Read --> Sig
    Gov["governance: RULE-document-reference"] --> Idx
```

Normative interfaces (Python, devkit-docs internal):

```python
# devkit_docs.features.documents.services.handoff
def handed_off(index: DocumentIndex, target: str) -> str | None: ...

# devkit_docs.features.remarks.models.remark
KINDS = ("caveat", "unverified", "diagnostic", "boundary")
SIGNALS = ("drifted", "target-settled", "issue-closed", "unresolved", "area-unknown", "promotion-candidate")
PROMOTION_THRESHOLD = 3

@dataclass(frozen=True)
class Anchor: path: str; digest: str

@dataclass(frozen=True)
class Remark:
    id: str; area: str; kind: str; targets: tuple[str, ...]; anchors: tuple[Anchor, ...]
    renewals: int; created_at: str; valid_while: str | None; tracked_by: str | None
    body: str; path: str; namespace: str  # workspace-relative path; "global" or the namespace name

@dataclass(frozen=True)
class Signal: name: str; detail: str; fix: str

@dataclass(frozen=True)
class RemarkView:
    remark: Remark; signals: tuple[Signal, ...]
    def to_dict(self) -> dict[str, object]: ...  # list JSON record

# devkit_docs.features.remarks.usecases.area (public; used by evidence)
@dataclass(frozen=True)
class RemarkReport: remarks: list[RemarkView]; notices: list[AdvisoryError]

class AreaRemarksUseCase(BaseUseCase):
    def execute(self, index: DocumentIndex, area: str | None, *, namespace: str | None = None,
                all_namespaces: bool = False, every_root: bool = False) -> RemarkReport: ...
```

CLI (`devkit docs remarks`, built on `devkit_dist.adapters.cli`: `boundary`, `FORMAT_OPTION`, `workspace_option`):

```text
devkit docs remarks add AREA --kind KIND --target ID... --slug SLUG --body TEXT [--anchor PATH]... [--tracked-by ID] [--valid-while TEXT] [--namespace NAME]
devkit docs remarks list [AREA] [--kind KIND] [--signal SIGNAL] [--namespace NAME | --all-namespaces] [--format text|json]
devkit docs remarks renew REMARK-ID... [--dry-run] [--format text|json]
devkit docs area AREA [--with-remarks]
```

Sentinels: `[REMARK_ADDED: <id> area= path=]`, `[REMARK: <id> area= kind= targets= signals= renewals= path=]`,
`[OK: remarks=0]`, `[REMARK_RENEWED: <id> renewals= path=]` (plus `dry_run=yes`), `[AREA_REMARK: <id> kind= signals=
renewals= path=]`; `AREA_SUMMARY` appends `remarks=` and `drifted=` after `blockers=`.

Codes (`features/remarks/models/errors.py`): `REMARK_INPUT_INVALID` (`ERROR`, input error, exit `2`, every failing
input in the message and `target_files`), `REMARK_INVALID` (`WARNING`), `REMARK_SIGNAL` (`NOTICE`, one per signal,
`[FIX]` per signal: renew after re-verification, delete or edit the remark, move the file for `area-unknown` naming
the target documents' area directory when they carry one area). `add` reuses `DOCS_AREA_UNKNOWN`.

## 4. Storage & State Management

Owners by the fact-type table of `living-spec-writing`:

| Fact | Owner |
| --- | --- |
| Remark location `<docs-root>/remarks/<area>/<remark-id>.md`, fields, ID grammar, digest form | CAP-DOCS-volatile-remarks (new) rules and section 4 (a format consumers author and parse, so a capability interface) |
| Index exclusion of remark paths | CAP-DOCS-document-model#index-exclusions (renamed) |
| Remark ID derivation (UTC `YYYYMMDDTHHMMSSZ`, `secrets.token_hex(4)`, slug) and digest derivation (SHA-256, CRLF to LF for UTF-8 text) | CAP-DOCS-volatile-remarks (new) **Remark identity** and **Anchor digests** rules: consumers see and compare both; no design document is warranted for one small format |
| Signal order (`SIGNALS` above), list order (area, then ID), `AREA_REMARK` order (ID) | CAP-DOCS-volatile-remarks (new) and `CAP-DOCS-document-lookup` |
| Lock `.devkit/transient/docs/remarks.lock` | CAP-DOCS-volatile-remarks (new) **Remark writes** rule |
| Codes `REMARK_*` | CAP-DOCS-volatile-remarks (new) section 4.5 table |
| Hygiene extension name `docs-remarks` | CAP-DOCS-volatile-remarks (new) **Remark hygiene**; example in `CAP-GOV-evaluation-lifecycle` |

File format (frontmatter keys in this order on write; unknown keys kept after them; body after the closing `---`):
`kind`, `targets`, `anchors` (`- path:` / `digest: sha256:<hex>`), `valid_while` (omitted when absent), `tracked_by`
(omitted when absent), `renewals`, `created_at` (`YYYY-MM-DD`). Writes: `atomic_write_text` under `file_lock` on
`.devkit/transient/docs/remarks.lock` (directory created), from validation to the last write. Design, domain and
operations impact: none (bounded reasons in `reconcile.md`): no design or domain document covers the document system's
file stores, and no operations document routes hygiene notices.

## 5. Error Handling & Edge Cases

- `add`: unknown area first (`DOCS_AREA_UNKNOWN`, exit `2`); then all other input failures collected into one
  `REMARK_INPUT_INVALID`. Slug uniqueness is checked across every docs root's `remarks/<area>/` (invalid files
  included by their stem's slug when the stem parses). Readers accept duplicate slugs (merged parallel branches).
- `renew`: all named IDs resolved and validated before the first write; any failure refuses all.
- Readers: an invalid file (parse failure, missing required field, `id`/`reconcile_id`, conflict markers `<<<<<<< `,
  `=======`, `>>>>>>> ` at line start, stem off the grammar, `*.md` at the wrong depth) is skipped with
  `REMARK_INVALID`; `README.md` is ignored.
- Anchors: resolved with `Path.resolve(strict=True)`; refused outside the workspace, under `.git/` or
  `.devkit/transient/`, named `.env`/`.env.*`, missing or not a regular file. A missing anchor at read time is
  `drifted`, never an error.
- No Git: the remarks feature imports no Git helper; tests run in workspaces without `.git`.

## 6. Verification & Test Plan

- Unit tests: `packages/devkit-docs/tests/unit/features/remarks/` (model parse/serialize, ID grammar, digest).
- Integration tests: `packages/devkit-docs/tests/integration/features/remarks/` (add, list, renew, signals, invalid
  files, hygiene, lock, no Git), `.../documents/test_index.py` (remark exclusion, markers moved to
  CAP-DOCS-document-model#index-exclusions (renamed)), `.../evidence/test_area_remarks.py` (area layer, `null`/`-` when off),
  the existing `RULE-document-reference` tests unchanged.
- AC map: AC-01..AC-09, AC-11 → remarks integration and unit tests; AC-10 → `test_index.py`; AC-12 →
  `test_area_remarks.py`; AC-13 → `test_hygiene.py` (entry point and notices); AC-14 → `devkit rules check`
  (`RULE-architecture`) plus the existing document-reference tests.
- Commands: `uv run ruff check`, `uv run ruff format --check`, `just check`, `just test-affected` (with its
  `mode=full` fallback), `uv run devkit sync --check`, `uv run devkit rules check`, `uv run devkit generated check`.
- Before/after: the baseline is the head with the change disabled (base `9bdef034ded6c91ff7279804aba07fe91ac9e282`
  has no `devkit docs remarks` group and `area` has no `--with-remarks`); the after measurement runs the new commands
  on a probe workspace under the ignored probe path.
