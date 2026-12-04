---
id: PLAN-rule-status-lookup
spec: SPEC-rule-status-lookup
---

# Technical Plan: `SPEC-rule-status-lookup` Computed rule status from contract markers, rule lookup and per-area status report

## 1. Constitution & Invariant Review

None beyond the accepted decisions. The design follows `ADR-computed-rule-status` and `ADR-rule-show` and reads the
rule record of `ADR-rule-markers`. One feature edge is added, `devkit_docs.features.evidence` →
`devkit_docs.features.governance` (`.devkit/architecture.toml` `feature_dependencies`), accepted by the user in
Planning; it stays acyclic because governance does not import evidence. `ARCH-08-1-agent-output` and
`CAP-ADV-agent-advisory-protocol` hold: two new stable `WARNING` codes, additive sentinel fields and JSON keys, exit
codes unchanged.

## 2. Architecture Overview & Impact

- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-rule-status-lookup-target` (Living Spec targets for this plan and reconcile.md)

| Component | Change | AC |
| --- | --- | --- |
| `devkit_docs.features.evidence.services.status` (new) | `rule_status(rule, tests)`: the precedence of `ADR-computed-rule-status` decision 1; `tests=None` (no collection) yields the marker or `None`. `STATUSES` orders the four values. | AC-01 |
| `devkit_docs.features.evidence.usecases.report` | `RuleEvidence` carries the `Rule` and exposes `status`, `marker`, `work`; `to_dict` adds them; `EvidenceReport.statuses` counts the selection per status. | AC-02 |
| `devkit_docs.features.evidence.cli.commands` | `[RULE_EVIDENCE: ...]` appends `status= marker= work=`; `[EVIDENCE_SUMMARY: ...]` appends the four counts after `uncovered=`; JSON summary gains `statuses`. | AC-02 |
| `devkit_docs.features.evidence.services.entrypoints` (new) | `rule_entrypoints(root, text, rule, rule_id, path)`: reads `Entrypoints:` lines of a rule's extent and checks each item through `devkit_docs.utils.paths.normalize` and `devkit_docs.features.governance.services.entrypoint_paths.exists`. | AC-07 |
| `devkit_docs.features.evidence.usecases.show` (new) | `ShowRulesUseCase`: resolves every argument first, collects once, degrades on a collection error, assembles each `RuleLookup`. | AC-03 to AC-07 |
| `devkit_docs.features.evidence.cli.show` (new), `devkit_docs.cli` | `devkit docs show` and its registration. | AC-03 to AC-06 |
| `devkit_docs.features.evidence.models.errors` | `RuleEvidenceUncollectedWarning` (`RULE_EVIDENCE_UNCOLLECTED`), `RuleEntrypointInvalidWarning` (`RULE_ENTRYPOINT_INVALID`), both `WARNING`. | AC-06, AC-07 |
| `.devkit/architecture.toml` | `feature_dependencies.evidence` adds `devkit_docs.features.governance`. | AC-07, AC-09 |
| Living Spec, README, docs bundle `capability-writing` and `AGENTS.md` | The blueprint text; `devkit sync` regenerates the managed copies. | AC-09 |

## 3. Component & Interface Design

```python
# services/status.py
IMPLEMENTED, UNVERIFIED = "implemented", "unverified"
STATUSES = (IMPLEMENTED, UNVERIFIED, PLANNED, PARTIAL)
def rule_status(rule: Rule, tests: Sequence[EvidenceTest] | None) -> str | None

# services/entrypoints.py
@dataclass(frozen=True)
class RuleEntrypoints:
    paths: tuple[str, ...]                    # existing files, normalized, in written order, once each
    invalid: tuple[RuleEntrypointInvalidWarning, ...]
def rule_entrypoints(root: Path, text: str, rule: Rule, rule_id: str, path: str) -> RuleEntrypoints

# usecases/show.py
@dataclass(frozen=True)
class RuleLookup:  # one shown rule; to_dict() is ADR-rule-show decision 9's rule item
    document: Document; rule: Rule; alias: str | None; work_status: str | None
    tests: tuple[EvidenceTest, ...] | None   # None without a collection
    decisions: tuple[Document, ...]; entrypoints: tuple[tuple[str, str], ...]; text: tuple[str, ...]
@dataclass(frozen=True)
class RuleShow:
    head: str | None; collected: int | None; rules: list[RuleLookup]
    errors: list[AdvisoryError]; notices: list[AdvisoryError]
class ShowRulesUseCase(BaseUseCase):
    def __init__(self, collect: CollectEvidenceUseCase | None = None) -> None
    def execute(self, root: Path, ids: Sequence[str]) -> RuleShow
```

Flow of `execute`: load the index; for each argument, `split_citation` decides rule or not; a rule argument goes
through `index.lookup_rule`, any other argument is resolved (its own resolution error if it fails) and then refused
with `ArgumentError` (`ARGUMENT_INVALID`). Errors are gathered for every argument; with any error the use case returns
before collecting. Repeated arguments naming one canonical rule keep the first. Then one
`CollectEvidenceUseCase.execute`; an `EvidenceCollectionFailedError`, `EvidencePluginDisabledError` or
`EvidenceCollectionUnavailableError` becomes `RULE_EVIDENCE_UNCOLLECTED` with the message `rule evidence was not
collected: <CODE>: <message>` and the cause's `fix`, and every lookup gets `tests=None`. Decisions: the document's body
references inside the rule's extent in document order, each target resolved with `index.canonical`, kept when the
document is of kind `decision` or `proposal-decision`, once per canonical ID. Text: the document file's lines
`line..end_line`.

CLI (`cli/show.py`): text prints per rule `RULE_STATUS`, `RULE_DECISION`, `RULE_ENTRYPOINT`, `EVIDENCE_TEST` lines,
then `[RULE_SHOW: rules= collected= head=]`, then each `[RULE_TEXT: <rule ID> lines=<n>]` block; JSON prints `{"head",
"collected", "rules", "notices"}`. Argument errors print `{"errors", "notices"}` in JSON and exit through
`exit_on_problems` (`2` for the input errors). Warnings go through `echo_notices` and `exit_on_warnings`.

## 4. Storage & State Management

None. No format is persisted: the index exists only during one collection (`CAP-DOCS-contract-evidence` 3.2) and the
parse memo is unchanged (the rule record already carries `marker` and `work`). The new codes and sentinel fields are
owned by `CAP-DOCS-contract-evidence` section 4.

## 5. Error Handling & Edge Cases

- A rule whose slug is empty has no ID and is never selected (existing `_rules` filter).
- A rule of a capability whose file cannot be read again (removed between index and read) yields empty text; no
  separate code, as the index already read it a moment earlier.
- An `Entrypoints:` item naming `.` is a directory and invalid; a path that exists only through a symbolic link
  outside the workspace is invalid (`resolve_within`).
- A `work` that resolves to nothing has `work_status` null; status stays `planned`.
- Design, domain and operations: unaffected. `rg -l evidence docs/designs docs/domain docs/operations` finds no
  document about documents or evidence (blueprint "Unaffected"); the command adds no persisted format, domain term
  beyond the glossary row, or operational route.

## 6. Verification & Test Plan

- Unit: `packages/devkit-docs/tests/unit/features/evidence/test_status.py` (AC-01),
  `test_entrypoints.py` (AC-07).
- Integration: `packages/devkit-docs/tests/integration/features/evidence/test_report.py` (AC-02, updated lines),
  `test_show.py` (AC-03 to AC-07) with a stubbed collection run.
- E2E: `packages/devkit-docs/tests/e2e/features/evidence/test_evidence.py` gains a `devkit docs show` run and the
  `statuses` summary (AC-08).
- Living Spec and guidance (AC-09): `uv run devkit sync --check`, `uv run devkit rules check --ci --base 96da3f0d8`.
- Gates: ruff and pyright on devkit-docs, `just test-affected --base 96da3f0d8`, `git diff --check`.
