---
id: PLAN-opt-in-contract-evidence
spec: SPEC-opt-in-contract-evidence
---

# Technical Plan: `SPEC-opt-in-contract-evidence` Make contract evidence opt-in and retire inline review rule markers

## 1. Constitution & Invariant Review

The decisions are accepted: `ADR-opt-in-contract-links` (status tokens, area summary, `[review]` retirement, no
delivery obligation) and `ADR-warning-contract-validation` (warning validation, strict option, `invalid` index list,
`EVIDENCE_MARKER_INVALID`). They supersede `ADR-review-rule-status` entirely and parts of `ADR-computed-rule-status`,
`ADR-rule-show`, `ADR-contract-marker-plugin`, `ADR-collected-rule-evidence` and `ADR-capability-rule-ids`; reconcile
records the supersession lines `RULE-decision-supersession` requires. No new ADR is needed.

`ARCH-05-2-components`: everything stays in existing layers: the plugin adapter
(`devkit_docs.adapters.pytest_plugin`), `devkit_docs.features.evidence`, `devkit_docs.features.documents`
(`models.rules`) and `devkit_spec.features.governance` over its existing edge to `devkit_docs.features.documents`. No
`feature_dependencies` edge or `public_modules` entry changes. `ARCH-08-1-agent-output`: one new sentinel kind
(`[EVIDENCE_AREA: ...]`), one new `UPPER_SNAKE` warning (`EVIDENCE_MARKER_INVALID`) raised as `AdvisoryError` data
under `notices`, the retired `--status` values as `ARGUMENT_INVALID` exit `2`.

## 2. Architecture Overview & Impact

- Target Area: capabilities/documents/
- Target Docs Blueprint: `PROP-opt-in-contract-evidence-target` (Living Spec targets for this plan and reconcile.md)

| Component | Change |
| --- | --- |
| `adapters/pytest_plugin.py` | `ContractMarkerWarning(pytest.PytestWarning)`; `--contract-strict` option and boolean ini `contract_strict`; warning mode (one `item.warn` per bad argument; an escalated warning caught and turned into the module's collection error), project lookup warning (one per process, on the first marked item), strict mode (today's collection errors), index mode (no warning, `invalid` stashed, lookup failure fails collection). |
| `features/evidence/usecases/validate.py` | `Validation` keeps the valid links of every test (a test with a bad argument keeps its other links) and gains `lookup: AdvisoryError \| None`, set when the project lookup fails (then no argument is resolved). |
| `features/evidence/models/evidence.py` | `InvalidLink(node, argument, code, message)`; `EvidenceIndex.invalid` (written always, read optionally). |
| `features/evidence/services/index.py`, `usecases/index.py` | `build_index` and `WriteEvidenceIndexUseCase` take the invalid list. |
| `features/evidence/usecases/collect.py`, `services/sources.py` | The merged index keeps the pytest run's `invalid`; a source's `invalid` is ignored. |
| `features/evidence/services/status.py` | `LINKED`, `UNLINKED`; `STATUSES = (linked, unlinked, planned, partial)`; `RETIRED` maps `implemented`, `unverified`, `review` to their `[FIX]`; `review_tested` removed. |
| `features/evidence/models/errors.py` | `EvidenceMarkerInvalidWarning` (`EVIDENCE_MARKER_INVALID`, `WARNING`); `RuleReviewTestedNotice` removed. |
| `features/evidence/usecases/report.py`, `cli/commands.py` | Retired-status check, `areas` counts, `EVIDENCE_MARKER_INVALID` notices, `[EVIDENCE_AREA: ...]` and `summary.areas`. |
| `features/evidence/usecases/show.py`, `cli/show.py` | No `RULE_REVIEW_TESTED`; help text on the new tokens. |
| `features/documents/models/rules.py`, `models/model.py`, `__init__.py` | `REVIEW` removed; the marker pattern reads `planned` and `partial` only. |
| `devkit_spec/base/errors.py`, `features/governance/usecases/hygiene.py` | `ReviewMalformedNotice` and the `REVIEW` branch removed. |
| Bundles `docs`, `spec`, `maintenance` | `capability-writing`, capability template, `spec-sync`, `reconcile-reviewer`, `spec-review`, `drift-reconciliation`; `devkit sync` projects them. |
| `docs/capabilities/` | 136 `[review]` markers stripped (the 137th sits on **Marker review**, which this change deletes); the planned rules of `CAP-DOCS-contract-evidence` land with the removals the blueprint lists. |

No new dependency.

### Planned Boundaries:
- `docs/architecture/ARCH-05-2-components.md`
- `docs/capabilities/`
- `docs/decisions/`
- `docs/steering/glossary.md`
- `guides/INSTALL_GUIDE.md`
- `packages/devkit-docs/README.md`
- `packages/devkit-docs/src/devkit_docs/adapters/pytest_plugin.py`
- `packages/devkit-docs/src/devkit_docs/features/documents/`
- `packages/devkit-docs/src/devkit_docs/features/evidence/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/`
- `packages/devkit-docs/tests/`
- `packages/devkit-spec/src/devkit_spec/base/`
- `packages/devkit-spec/src/devkit_spec/bundles/spec/`
- `packages/devkit-spec/src/devkit_spec/features/governance/`
- `packages/devkit-spec/tests/`
- `packages/devkit-catalog/src/devkit_catalog/maintenance/`
- `packages/devkit-catalog/tests/`

### Excluded Boundaries:
- `specs/` outside this unit
- `docs/proposals/`, `docs/roadmap/`, `.github/`, root `pyproject.toml`, `.devkit/architecture.toml`
- `packages/devkit-docs/pyproject.toml` and `packages/devkit-dist/pyproject.toml` stay unchanged
  (`ADR-warning-contract-validation` clause 8)

## 3. Component & Interface Design

```python
# devkit_docs.adapters.pytest_plugin
class ContractMarkerWarning(pytest.PytestWarning): ...
# options: --contract-index PATH, --contract-strict; ini: contract_strict (bool, default false)

# devkit_docs.features.evidence.models.evidence
@dataclass(frozen=True)
class InvalidLink:
    node: str; argument: str; code: str; message: str
@dataclass(frozen=True)
class EvidenceIndex:
    collected: int
    rules: Mapping[str, tuple[EvidenceTest, ...]]
    invalid: tuple[InvalidLink, ...] = ()

# devkit_docs.features.evidence.services.status
LINKED, UNLINKED = "linked", "unlinked"
STATUSES = (LINKED, UNLINKED, PLANNED, PARTIAL)       # summary order
def rule_status(rule: Rule, tests: Sequence[EvidenceTest] | None) -> str | None
```

```text
[EVIDENCE_AREA: <area|-> rules=<n> linked=<n> unlinked=<n> planned=<n> partial=<n>]
[EVIDENCE_SUMMARY: rules=<n> covered=<n> uncovered=<n> linked=<n> unlinked=<n> planned=<n> partial=<n> collected=<n> head=<commit>]
```

JSON: `summary.statuses` = `{linked, unlinked, planned, partial}`; `summary.areas` = `[{area, rules, statuses}]` sorted
by area, `""` first. Index: `{"version": 1, "collected", "rules", "invalid": [{"node", "argument", "code",
"message"}]}`. The warning text is `<CODE> <node ID> argument=<argument>: <message>`, then `fix: <fix>` and the opt-out
sentence, each on its own line.

## 5. Error Handling & Edge Cases

- A warning escalated by the project's filters is caught per argument inside `pytest_collection_modifyitems`; the
  module's items are removed and one failed collect report names every escalated argument, so the session never
  aborts with an internal error.
- With `--contract-index`, warning mode is off (no filter can stop the evidence collection); a failing project lookup
  fails collection as strict validation does.
- `devkit docs evidence` passes no strict option; a project that sets `contract_strict = true` gets
  `EVIDENCE_COLLECTION_FAILED` on an invalid marker, as before.
- Duplicate collect-report lines for one module are emitted once (today's behavior).

## 6. Verification & Test Plan

| Scenario | Tests |
| --- | --- |
| AC-01, AC-02, AC-03 | `packages/devkit-docs/tests/integration/features/evidence/test_report.py`, `packages/devkit-docs/tests/unit/features/evidence/test_status.py` |
| AC-04 | `packages/devkit-docs/tests/integration/features/evidence/test_show.py` |
| AC-05 | `packages/devkit-docs/tests/unit/features/documents/test_rule_markers.py`, `packages/devkit-spec/tests/integration/features/governance/test_hygiene.py` |
| AC-06 to AC-10 | `packages/devkit-docs/tests/integration/adapters/test_pytest_plugin.py` |
| AC-11 | `packages/devkit-docs/tests/integration/features/evidence/test_report.py`, `test_show.py` |
| AC-12 | `rg` over `docs/capabilities/` and `uv run devkit docs evidence -n 0 --format json` before and after |
| AC-13 | guidance tests in `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`, `packages/devkit-docs/tests/integration/bundles/docs/`, `packages/devkit-catalog/tests/integration/bundles/` |
| AC-14 | `uv run devkit rules check` on the unit and the touched documents |

Commands: `just lint`, the repository type check, `just test-affected` (with its `mode=full` fallback),
`uv run devkit rules check`. Baseline for the outcome: `devkit docs evidence -n 0 --format json` at the handoff head
(rules 803, implemented 593, review 137, planned 73), recorded in `tmp/dev-probe/` before any code change.
