---
id: PLAN-external-evidence-source-scoping
spec: SPEC-external-evidence-source-scoping
---

# Technical Plan: `SPEC-external-evidence-source-scoping` Add scope-aware graceful external evidence sources and Vitest tag CI

## 1. Constitution & Invariant Review

- The behavior changes are decided by `ADR-scoped-evidence-sources`, `ADR-unavailable-evidence-source`,
  `ADR-warning-source-keys` and `ADR-opt-in-vitest-contract-tags` (promoted at handoff, with the "Superseded in part"
  lines on `ADR-external-evidence-sources`, `ADR-evidence-source-failure` and `ADR-vitest-rule-tags`). No other ADR is
  needed.
- `ARCH-05-2-components`: no package, feature or layer is added; `features/evidence/` keeps its layers (the run in
  `repositories/`, validation and merge in `services/`, the flow in `usecases/`, output in `cli/`), and devkit-docs
  imports no consumer. The capability resolution of `capabilities` uses `features/documents`, an existing edge.
- `ARCH-08-1-agent-output`: the new warning `EVIDENCE_SOURCE_UNAVAILABLE` is an `AdvisoryError` with a stable code and
  a deterministic `[FIX]`; warnings change the exit only under `--strict`.
- `CAP-WT-task-worktrees`: unchanged; only this repository's `[worktree] setup` value changes.
- Design, domain and operations: no `DESIGN-`, `DOMAIN-` or `OPS-` document describes evidence collection (blueprint
  "Unaffected, with reason"); none is touched.

## 2. Architecture Overview & Impact

- Target Area: capabilities/documents/ and capabilities/viewer/
- Target Docs Blueprint: `PROP-external-evidence-source-scoping-target` (Living Spec targets for this plan and
  `reconcile.md`)

| Component | Change |
| --- | --- |
| `features/evidence/models/source.py` | `EvidenceSource.capabilities: tuple[str, ...] \| None` (canonical IDs) |
| `features/evidence/models/evidence.py` | `InvalidLink.source` (`pytest` default, not in the index format); `UnavailableSource`; `EvidenceIndex.unavailable` (not in the index format) |
| `features/evidence/models/errors.py` | `EvidenceSourceUnavailableWarning` (`EVIDENCE_SOURCE_UNAVAILABLE`, `WARNING`); `SOURCE_OUT_OF_SCOPE` code; narrower `EvidenceSourceFailedError` text |
| `features/evidence/repositories/sources.py` | `SourceRun.missing` when the bare command is not on `PATH` (checked with `shutil.which` before starting) |
| `features/evidence/services/sources.py` | `parse_sources(root, entries, index)` validates `capabilities`; `source_keys` returns key problems as `InvalidLink` items and enforces the scope; `routed(sources, capabilities)`; `merge` carries every source's invalid items |
| `features/evidence/usecases/collect.py` | `execute(root, index=None, capabilities=None)`: routing, unavailable handling, key warnings instead of the key failure |
| `features/evidence/services/status.py` | `scoped_status(...)`: no status for an `unlinked` rule in an unavailable source's scope |
| `features/evidence/usecases/report.py`, `cli/commands.py` | selection capabilities passed to the collection; `RuleEvidence.status` nullable; `uncollected` count; `covered`/`uncovered`/`--uncovered`/`--status` skip uncollected rules; source key and unavailable warnings |
| `features/evidence/usecases/show.py` | rule arguments' capabilities passed to the collection; status of an unavailable source's scope; its warning instead of `RULE_EVIDENCE_UNCOLLECTED` |
| `features/documents/repositories/config.py` | template source example gains `capabilities` |
| `scripts/viewer.sh` | `contract-index` exits `69` without `node` or `node_modules` |
| `.devkit/config.toml`, `.github/workflows/ci.yml` | scoped `viewer` source; `setup = "just init"`; CI `viewer` job `just init` and strict evidence step |
| Docs | `CAP-DOCS-contract-evidence`, `CAP-VIEW-repository-viewer` (planned rules land), README, install guide, CI/CD and viewer reference |

No new dependency.

## 3. Component & Interface Design

```text
evidence/show ──selection capabilities──▶ CollectEvidenceUseCase.execute(root, index, capabilities)
                                            ├─ parse_sources(root, entries, index)       DOCS_CONFIG_INVALID first
                                            ├─ pytest collection                          EVIDENCE_COLLECTION_* / PLUGIN_DISABLED
                                            └─ for source in routed(sources, capabilities):
                                                 run_source → missing or exit 69  → UnavailableSource (warning)
                                                            → other failure       → EVIDENCE_SOURCE_FAILED (stop)
                                                            → index → source_keys → tests + InvalidLink(source=…)
                                          ◀── EvidenceIndex(collected, rules, invalid, unavailable)
```

```python
@dataclass(frozen=True)
class EvidenceSource:
    name: str
    command: tuple[str, ...]
    cwd: str | None = None
    setup: str | None = None
    capabilities: tuple[str, ...] | None = None  # canonical capability IDs; None runs for every selection

@dataclass(frozen=True)
class UnavailableSource:
    name: str
    capabilities: tuple[str, ...] | None  # None: every capability
    notice: AdvisoryError                 # EVIDENCE_SOURCE_UNAVAILABLE

class CollectEvidenceUseCase(BaseUseCase):
    def execute(self, root: Path, index: DocumentIndex | None = None,
                capabilities: Collection[str] | None = None) -> EvidenceIndex: ...
```

- Routing: a source runs when `capabilities` is `None` (a library caller without a selection) or its own
  `capabilities` is `None` or intersects the selection's capability IDs. `devkit docs evidence` passes the capability
  IDs of the rules selected after `ID` arguments and `--area`; `devkit docs show` those of its rule arguments.
- Unavailable: `SourceRun.missing` (bare first element, `shutil.which` finds nothing on the inherited `PATH`) or exit
  `69`; any index written is ignored. Message: `source <name> is unavailable (capabilities: <IDs>|every capability):
  <command not found on PATH | exited 69:\n<last 40 lines>>`; `[FIX]` the `setup` or a generic fix.
- Key validation: a key that is not a rule ID (`CONTRACT_MARKER_INVALID`), does not resolve (resolution code) or, for a
  scoped source, resolves to a rule of another capability (`EVIDENCE_SOURCE_OUT_OF_SCOPE`) becomes
  `InvalidLink(node=<first node>, argument=<key>, code, message, source=<name>)`; a source's own `invalid` items get
  `source=<name>`. The report warns each as `EVIDENCE_MARKER_INVALID` (`source <name>: rule key <key> is invalid
  (<code>): ...` for a source, the pytest text unchanged); `show` ignores `invalid`.
- Status: `scoped_status(rule, tests, planned, uncollected_scope)`: the computed status, except `None` when the rule's
  capability is in an unavailable source's scope (any capability for an unscoped one) and the status is `unlinked`
  (no counted test and no `planned` or `partial` marker or planned capability).
- Output: `[RULE_EVIDENCE: ... status=-]`, `[EVIDENCE_SUMMARY: ... partial=<n> uncollected=<n> collected=<n> ...]`,
  JSON `summary.uncollected` and `rules[].status: null`; `show` prints `status=-` / `null` as it already does without
  a collection.

## 4. Error Handling & Edge Cases

- `capabilities` problems (`[]`, a non-list, a non-string or empty item, a repeat after canonicalization, an
  unresolved ID, a non-capability document) are `DOCS_CONFIG_INVALID` naming `tool.docs.evidence.sources[<i>]` and
  the value; the document index is loaded before the pytest collection when any source declares `capabilities`.
- The first broken source still stops the collection; unavailable sources before it do not change that.
- A path-like command (`./x`, `/usr/bin/x`, `tools/x`) that cannot start stays `EVIDENCE_SOURCE_FAILED`.
- `scripts/viewer.sh contract-index`: `node` missing is checked before `node_modules`; `DEVKIT_CONTRACT_INDEX` missing
  stays exit `2`; Vitest's focused-test exit stays `1`.
- An empty selection (no capability) runs only unscoped sources; no notice is added.

## 5. Verification & Test Plan

| AC | Tests and checks |
| --- | --- |
| AC-01 | `packages/devkit-docs/tests/integration/features/evidence/test_sources.py` (malformed `capabilities` cases, alias) |
| AC-02 | `test_source_scope.py` (new): skipped and run per `ID`, `--area`, `show`; `--uncovered`/`--status` keep routing |
| AC-03, AC-04 | `test_sources.py`: out-of-scope key, invalid keys and source `invalid` items warn; `--strict` exit `1`; `show` no warning |
| AC-05, AC-06, AC-07 | `test_unavailable_source.py` (new): exit `69`, bare command missing, statuses, `uncollected`, `--status`/`--uncovered`, `show` |
| AC-08 | `test_sources.py` existing failure cases, path-like command |
| AC-09 | `packages/devkit/tests/integration/package/test_viewer_script.py` `contract-index` cases |
| AC-10 | Inspection of `.devkit/config.toml` and `.github/workflows/ci.yml`; `uv run devkit docs evidence --strict --limit 1` with the frontend dependencies |
| AC-11 | `packages/devkit-docs/tests/integration/features/documents/test_config_template.py`; doc read-through |

Commands: `just lint-check`, `just typecheck` (or the repository's type-check recipe), `just test-affected` (its
`mode=full` fallback kept), `[FRONTEND_CHECK: ...]` when it prints one, `uv run devkit rules check` on the unit and the
touched documents. The pytest collection of the CI `viewer` job after `just init` alone cannot be reproduced in this
worktree (it already has the full environment); the Host verifies it in CI.
