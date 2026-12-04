---
id: PLAN-evidence-area-notice
spec: SPEC-evidence-area-notice
---

# Technical Plan: `SPEC-evidence-area-notice` Notice when devkit docs evidence --area matches no capability

## 1. Constitution & Invariant Review

None. The change adds a `NOTICE`-level advisory returned under `notices`, as `ARCH-08-1-agent-output` prescribes for
a condition of a successful command; `--strict` does not count notices (section 6), so exit codes are unchanged. No
ADR applies: `ADR-collected-rule-evidence` and `ADR-computed-rule-status` do not cover the area filter.

## 2. Architecture Overview & Impact

- `devkit_docs.features.evidence.models.errors`: new `EvidenceAreaNoMatchNotice(DocsError)`, code
  `EVIDENCE_AREA_NO_MATCH`, level `NOTICE`.
- `devkit_docs.features.evidence.usecases.report`: `EvidenceReportUseCase.execute` computes the selection before
  `--area`, filters it as before (case-insensitive substring of `Document.area`) and, when `area` is given and no
  selected capability's area contains it, appends the notice to `EvidenceReport.notices` after the index problems.
  The CLI adapter already prints and serializes `report.notices` and applies `exit_on_warnings`, so it is unchanged.
- No new dependency or feature edge. `devkit docs list --area` (`documents` feature) is untouched (spec Non-Goal 2).

## 3. Component & Interface Design

```python
class EvidenceAreaNoMatchNotice(DocsError):
    code = "EVIDENCE_AREA_NO_MATCH"
    level = Level.NOTICE
```

Message: `--area <text>: no area of the selected capabilities contains this text; the filter was applied as given`;
`target_files=["--area"]`; `fix`: `Pass a text one of these areas contains: <a>, <b>` (distinct non-empty areas of
the pre-filter selection, sorted), or `No selected capability has an area; drop --area` when there is none.

The code is owned by `CAP-DOCS-contract-evidence` (section 3.3 new rule, section 4.7 error code table).

## 4. Error Handling & Edge Cases

- `--area ""` applies no filter (unchanged) and emits no notice.
- An `ID` selection narrows the listed areas to the named capabilities (spec AC-04).
- `--uncovered` emptying a matched selection emits no notice.

## 5. Living Spec impact

- `CAP-DOCS-contract-evidence`: section 3.3 gains a rule for the unmatched area; section 4.7 gains the
  `EVIDENCE_AREA_NO_MATCH` row; section 4.6 states that notices never change the exit.
- Design, domain and operations: unaffected. The change adds one advisory to an existing command; it introduces no
  persisted format, identity, domain concept or operational procedure.

## 6. Verification & Test Plan

- `packages/devkit-docs/tests/integration/features/evidence/test_report.py`: AC-01 to AC-04 through `CliRunner` with
  the stubbed collection, marked `contract` with the new rule ID.
- `uv run ruff check packages/devkit-docs`, `uv run pyright packages/devkit-docs`.
- `uv run devkit rules check --ci --base f048e2e9b`, `just test-affected --base f048e2e9b`, `git diff --check`,
  `uv run devkit sync --check`.
- Before/after: `uv run devkit docs evidence --area WT` on this repository, with the change disabled (stash-free:
  the pre-change behavior is the recorded feedback measurement at 6c65d74b5, `rules=0` and no notice) and at the
  head.
