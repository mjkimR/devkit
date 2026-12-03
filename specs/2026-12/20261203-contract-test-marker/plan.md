---
id: PLAN-contract-test-marker
spec: SPEC-contract-test-marker
---

# Technical Plan: `SPEC-contract-test-marker` contract pytest marker with collection-time validation and coverage report

## 1. Constitution & Invariant Review

None. The design follows `ADR-contract-marker-plugin` and `ADR-collected-rule-evidence` as accepted.
`ARCH-05-2-components`: the plugin is a transport adapter beside `adapters/cli.py` that calls use cases of a new
`devkit_docs.features.evidence` feature; the feature depends on `devkit_docs.features.documents` (rule resolution) and
`devkit_dist.features.project` (project lookup), declared in `.devkit/architecture.toml`; no lower package imports
`devkit_docs`, `devkit-dist` configuration names no `devkit_docs` module, and no `public_modules` entry is needed
because no other package imports the feature. `ARCH-08-1-agent-output` and `CAP-CLI-agent-cli-toolkit`: one sentinel
per result or one JSON object, `UPPER_SNAKE` codes raised as `AdvisoryError`, exit `2` when the report cannot run.

## 2. Architecture Overview & Impact

- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-contract-test-marker-target` (Living Spec targets for this plan and reconcile.md)

| Component | Change |
| --- | --- |
| `adapters/pytest_plugin.py` (new) | The `devkit-contract` plugin: `pytest_addoption` (`--contract-index PATH`), `pytest_configure` (marker line; usage error without `--collect-only`), `pytest_collection_modifyitems` (validation, collection errors, removal of failed modules' items), `pytest_collection_finish` (index file). Imports only pytest at module level. |
| `features/evidence/models/evidence.py` (new) | `MarkUse`, `EvidenceTest`, `EvidenceIndex` (JSON round trip, `INDEX_VERSION`), `RuleEvidence`, `EvidenceReport`. |
| `features/evidence/models/errors.py` (new) | `ContractMarkerInvalidError` (`CONTRACT_MARKER_INVALID`), `EvidenceCollectionFailedError`, `EvidencePluginDisabledError`, `EvidenceCollectionUnavailableError`. |
| `features/evidence/services/marks.py` (new) | Pure mark-form logic: `marker_arguments` (form check), `counting` (skip / xfail / skipif classification). |
| `features/evidence/repositories/collection.py` (new) | `run_collection(root, python)`: the `--collect-only --contract-index` subprocess in a temporary directory deleted before return; `pytest_available(python)`; `git_head(root)`. |
| `features/evidence/usecases/validate.py` (new) | `ValidateContractMarkersUseCase`: canonical rule IDs or problems per collected test; loads the project and index only when called with a marked test. |
| `features/evidence/usecases/collect.py` (new) | `CollectEvidenceUseCase`: runs the collection and returns the `EvidenceIndex`; the reusable library entry for later proposals. |
| `features/evidence/usecases/report.py` (new) | `EvidenceReportUseCase`: ID / area / uncovered selection, counts, paging. |
| `features/evidence/cli/commands.py` (new), `cli.py` | `devkit docs evidence`, mounted in the `docs` group. |
| `pyproject.toml` (root and nine packages) | `--strict-markers` in `addopts`; `devkit-dist` adds the `contract` marker line; `devkit-docs` adds the `pytest11` entry point. |
| `.devkit/architecture.toml` | `devkit_docs` `features` gains `evidence` with its two edges. |

New dependency: none at runtime. pytest is imported only by the plugin, which pytest itself loads, and the report
runs pytest as a subprocess.

### Planned Boundaries:
- `pyproject.toml`
- `packages/devkit-advisory/pyproject.toml`
- `packages/devkit-cli/pyproject.toml`
- `packages/devkit-core/pyproject.toml`
- `packages/devkit-dist/pyproject.toml`
- `packages/devkit-docs/pyproject.toml`
- `packages/devkit-mcp/pyproject.toml`
- `packages/devkit-spec/pyproject.toml`
- `packages/devkit-viewer/pyproject.toml`
- `packages/devkit/pyproject.toml`
- `packages/devkit-docs/src/devkit_docs/`
- `packages/devkit-docs/tests/`
- `packages/devkit-docs/README.md`
- `.devkit/architecture.toml`
- `docs/capabilities/documents/`
- `docs/architecture/ARCH-05-2-components.md`
- `docs/steering/glossary.md`
- `docs/development/reference/README.md`
- `guides/INSTALL_GUIDE.md`

### Excluded Boundaries:
- `docs/decisions/`
- `specs/`

## 3. Component & Interface Design

```text
pytest ──pytest11──▶ adapters/pytest_plugin ──▶ evidence.usecases.validate ──▶ documents.DocumentIndex.lookup_rule
                                                     │                       └─▶ dist project.find_project_root
                     (--collect-only --contract-index PATH) ──▶ JSON index file
devkit docs evidence ──▶ evidence.cli ──▶ usecases.report ──▶ usecases.collect ──▶ repositories.collection (subprocess)
```

```python
# devkit_docs.features.evidence.models.evidence
@dataclass(frozen=True)
class MarkUse:            # one contract mark of a collected test
    args: tuple[object, ...]
    kwargs: Mapping[str, object]

@dataclass(frozen=True)
class EvidenceTest:       # one collected test of a rule
    node: str
    counted: bool
    reason: str | None    # "skip" | "xfail" | None
    conditional: bool

@dataclass(frozen=True)
class EvidenceIndex:      # the --contract-index file
    collected: int
    rules: Mapping[str, tuple[EvidenceTest, ...]]   # canonical rule ID -> tests in collection order
    def to_dict(self) -> dict[str, object]          # {"version": 1, "collected": n, "rules": {id: [test...]}}
    @classmethod
    def from_dict(cls, data: object) -> EvidenceIndex

# usecases
class ValidateContractMarkersUseCase(BaseUseCase):
    def execute(self, rootpath: Path, tests: Sequence[tuple[str, Sequence[MarkUse]]]) -> Validation
    # Validation.rules: {node: tuple[canonical rule ID, ...]}, Validation.problems: [(node, argument, AdvisoryError)]
class CollectEvidenceUseCase(BaseUseCase):
    def execute(self, root: Path) -> EvidenceIndex
class EvidenceReportUseCase(BaseUseCase):
    def execute(self, root, ids, area, uncovered, offset, limit) -> EvidenceReport
```

Index file (`--contract-index PATH`), one JSON object:

```json
{"version": 1, "collected": 2, "rules": {"CAP-A-x#first": [{"node": "tests/test_a.py::test_one", "counted": true, "reason": null, "conditional": false}]}}
```

Command surface (`target-docs.md` section 1): `devkit docs evidence [OPTIONS] [ID]...` with `-a/--area`,
`--uncovered`, `-n/--limit` (default 20, `0` all), `--offset`, `-w/--workspace-root`, `--format text|json`; text
`[RULE_EVIDENCE: ...]`, `[EVIDENCE_TEST: ...]` (only for a rule named by an argument), `[EVIDENCE_SUMMARY: ...]`,
`[PAGE: ...]`, `[NEXT_CMD: ...]`; JSON `{"head","summary","rules","total","offset","limit","next","notices"}`.

Counting (`services.marks.counting`), by mark form only: any `skip` mark excludes with reason `skip`; else an `xfail`
with no positional argument and no `condition` keyword excludes with reason `xfail`; `skipif` and an `xfail` with a
condition set `conditional`.

Persisted formats, identities and codes introduced, with their owner: the index file format, the canonical-ID
derivation for marker arguments (through `DocumentIndex.lookup_rule`), the report ordering (capability ID, then rule
order) and the four new codes are owned by CAP-DOCS-contract-evidence; the term "contract marker" by the glossary;
the plugin's place in the layering by `ARCH-05-2-components`. Design, domain and operations: unaffected
(`target-docs.md` section 9): the design and domain documents cover only delivery and distribution, and no
operations document routes pytest runs or document lookup.

## 4. Storage & State Management

Nothing is stored. The index exists only as the file named by `--contract-index`; the report writes it into a
`tempfile.TemporaryDirectory` outside the workspace and removes the directory before it returns, on every path. The
plugin keeps its per-run state in `config.stash`, never in module globals, so in-process pytester runs do not leak.

## 5. Error Handling & Edge Cases

- Plugin: a malformed mark → `CONTRACT_MARKER_INVALID`; an unresolved argument → the `DocsError` of
  `lookup_rule` (`DOCS_ID_*`, `DOCS_RULE_*`); a project lookup `AdvisoryError` (for example `DEVKIT_ROOT_NESTED`) →
  that code for every marked module. Each becomes one failed `CollectReport` per module, sent through
  `pytest_collectreport`, listing `<code> <node ID> argument=<repr>: <message>` lines and the opt-out sentence; the
  module's items are removed.
- `--contract-index` without `--collect-only` → `pytest.UsageError` in `pytest_configure` (exit `4`).
- Report: `ID` errors before collection; pytest not importable → `EVIDENCE_COLLECTION_UNAVAILABLE`; exit `4` with
  `--contract-index` unrecognized → `EVIDENCE_PLUGIN_DISABLED`; any exit other than `0` or `5`, or a missing or
  malformed index → `EVIDENCE_COLLECTION_FAILED` with the last 40 output lines.
- Migration: a consumer test already using its own `contract` marker fails collection after upgrading; the
  upgrade bullet and README name `-p no:devkit-contract` plus its own `markers` line.

## 6. Verification & Test Plan

| Scenario | Test |
| --- | --- |
| AC-01, AC-02, AC-03, AC-04, AC-05, AC-07, AC-08 | `packages/devkit-docs/tests/integration/adapters/test_pytest_plugin.py` (in-process `pytester`) |
| Counting and form checks | `packages/devkit-docs/tests/unit/features/evidence/test_marks.py`, `test_models.py` |
| AC-09 | `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py` |
| AC-06, AC-07 (dist ini), AC-10, AC-11, AC-13 (real collection) | `packages/devkit-docs/tests/e2e/features/evidence/test_evidence.py` (subprocess runs) |
| AC-10 to AC-13 (selection, output, errors with a stubbed collection) | `packages/devkit-docs/tests/integration/features/evidence/test_report.py` (`CliRunner`) |
| AC-14 | `uv run devkit rules check --ci --base a3a372836` |

Commands: `just lint-check`, `just check` (per `docs/development/setup.md` section 3), `just test-affected --base
a3a372836` (with its full fallback), `just test-affected --base a3a372836 --tier e2e` for the new E2E module,
`just test-dist`, a full `uv run pytest --collect-only -q` to confirm the tree collects under `--strict-markers`,
`devkit sync --check` and `git diff --check`. Baseline: the Planning measurement in
`MAT-contract-marker-planning-evidence` (7519 items collected); after the change the same command must still collect
every item without error.
