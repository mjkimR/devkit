---
id: TASKS-volatile-remarks-store
spec: SPEC-volatile-remarks-store
plan: PLAN-volatile-remarks-store
---

# Task Breakdown: `SPEC-volatile-remarks-store` Decoupled Volatile Remarks with Drift Signals

Wave 1 delivers the store, `add`, `list`, `renew` and the signals; wave 2 the `area --with-remarks` layer and the
hygiene extension (Planning decision 13). The Living Spec reflection beyond the new capability (`CAP-DOCS-document-lookup`,
`CAP-DOCS-namespaces`, `CAP-GOV-evaluation-lifecycle`, `ARCH-05-2-components`, the `ADR-volatile-remark-store`
reference repair) is stage evidence at `living-spec-draft`, not a task. The orchestrator owns
`.devkit/architecture.toml` (a reserved `.devkit` output): it declares the `remarks` feature, its edges, the
`evidence` edge and the public modules in the wave 1 combined commit, since `RULE-architecture` requires each public
module to exist.

Follow-up (Host second turn after SPEC-host-only-delivery-model landed): items 1, 2 and 4 are done in that turn;
item 3 stays open as `FB-handoff-rewrites-remark-files`.

1. (done) `docs/steering/glossary.md`: add the term **Volatile remark**: a non-actionable situational fact about current
   behaviour kept as one id-less file under a docs root's `remarks/<area>/` (CAP-DOCS-volatile-remarks); not
   feedback, not a `[partial]` rule, not an operations document and not adaptive-dev current context.
2. (done) `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-feedback/references/sweep.md`: add one
   routing line: a non-actionable unverified or situational fact is a volatile remark (`devkit docs remarks add`),
   not feedback.
3. (open, `FB-handoff-rewrites-remark-files`) `packages/devkit-spec/src/devkit_spec/features/proposals/services/rewrite.py` (denied in this unit; needs Host
   authority): `markdown_files` skips paths for which `devkit_docs.features.documents.in_remark_store` holds, with a
   handoff test keeping a remark file byte-identical; then drop the `[partial]` marker and its limit sentence from
   `CAP-DOCS-volatile-remarks#authored-resolution` (review-01 finding 1).
4. (done) `docs/capabilities/harness/CAP-HARN-command-mount.md` (outside this unit's write scope): add to the section 4.2
   subcommand catalog the row "| `devkit docs remarks add\|list\|renew` | `CAP-DOCS-volatile-remarks` |" after the
   `devkit docs evidence`, `show` row, and list the file as a `modified` target in this unit's `reconcile.md` in place
   of its waiver (reconcile-check-01 finding 1).

## Wave 1

- [x] [T-01] Index exclusion of remark stores, with the renamed **Index exclusions** rule and its tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py`, `packages/devkit-docs/src/devkit_docs/features/documents/__init__.py`, `packages/devkit-docs/tests/integration/features/documents/test_index.py`, `docs/capabilities/documents/CAP-DOCS-document-model.md`
  - _Requirements: AC-10_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-docs tests/integration/features/documents/test_index.py_
- [x] [T-02] Remarks feature: store, digests, signals, add, list, renew and the public handed-off mapping, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/remarks/`, `packages/devkit-docs/src/devkit_docs/features/documents/services/handoff.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py`, `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/tests/unit/features/remarks/`, `packages/devkit-docs/tests/integration/features/remarks/`
  - _Requirements: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09, AC-11, AC-14_
  - _Depends-On: none_
  - _Exit-Check: just test devkit-docs tests/unit/features/remarks tests/integration/features/remarks src/devkit_docs/bundles/docs/bundle/rules/document_reference_
- [x] [T-03] New capability CAP-DOCS-volatile-remarks with its interfaces and codes
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-volatile-remarks.md`
  - _Requirements: AC-01, AC-09_
  - _Depends-On: none_
  - _Exit-Check: uv run --frozen devkit rules check docs/capabilities/documents/CAP-DOCS-volatile-remarks.md_

## Wave 2

- [x] [T-04] Area rollup remark layer (`devkit docs area --with-remarks`), with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/usecases/area.py`, `packages/devkit-docs/src/devkit_docs/features/evidence/cli/area.py`, `packages/devkit-docs/tests/integration/features/evidence/test_area_remarks.py`, `packages/devkit-docs/tests/integration/features/evidence/test_area.py`, `packages/devkit-docs/tests/integration/features/evidence/test_area_blockers.py`, `packages/devkit-docs/tests/integration/features/evidence/test_area_shared.py`
  - _Requirements: AC-11, AC-12, AC-14_
  - _Depends-On: T-02_
  - _Exit-Check: just test devkit-docs tests/integration/features/evidence_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
- [x] [T-05] Hygiene extension `docs-remarks`, its entry point and the package README, with tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/remarks/usecases/hygiene.py`, `packages/devkit-docs/pyproject.toml`, `packages/devkit-docs/README.md`, `packages/devkit-docs/tests/integration/features/remarks/test_hygiene.py`
  - _Requirements: AC-11, AC-13_
  - _Depends-On: T-02_
  - _Exit-Check: just test devkit-docs tests/integration/features/remarks/test_hygiene.py_
  - _Exit-Check: uv run --frozen devkit rules check_
  - _Exit-Check: uv run --frozen devkit sync --check_
  - _Exit-Check: uv run --frozen devkit generated check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `0736d4a5a`; observed base `9bdef034ded6c91ff7279804aba07fe91ac9e282`; tasks T-01, T-02, T-03.

1. Changes: T-01 `features/documents/repositories/index.py` (`in_remark_store`, walk and `files=` skip), `features/documents/__init__.py` (export), `tests/integration/features/documents/test_index.py` (markers moved to `#index-exclusions`, remark-store tests), `docs/capabilities/documents/CAP-DOCS-document-model.md` (**Index exclusions**). T-02 the new `features/remarks/` feature (models, repositories, services, usecases `add`, `listing`, `renew`, `area`, CLI group), `features/documents/services/handoff.py`, `features/governance/usecases/document_reference.py` (calls `handed_off`), `cli.py` (mounts `remarks`), unit and integration tests under `tests/{unit,integration}/features/remarks/`. T-03 `docs/capabilities/documents/CAP-DOCS-volatile-remarks.md`. Orchestrator: `.devkit/architecture.toml` (the `remarks` feature, its edges, the `evidence` edge, public modules `documents.services.handoff` and `remarks.usecases.area`); in T-02's boundary `features/remarks/models/errors.py` (`REMARK_INVALID` fix without placeholders, `REMARK_SIGNAL` `brief`); in T-03's boundary two `devkit docs area --with-remarks` mentions reworded until wave 2 lands the option; the unit's `target-docs.md` old rule citation unquoted. No sync output.
2. Deviations: `Remark` keeps unknown frontmatter keys in an `extra` field; `add` also refuses an empty body or one holding conflict-marker lines; an unknown `--namespace` is `ARGUMENT_INVALID`; the drifted fix names the command through the project's agent invocation prefix; an anchor that fails validity at read time counts as missing (`drifted`).
3. Checks: `just test devkit-docs` 1495 passed; `just test-affected --base 0736d4a5a` 8060 passed, 2 failed in `test_agent_output_contract.py` (placeholder fix, brief notice), fixed and rerun 44 passed; `just lint-check` passed; `just check docs` 0 errors; `uv run devkit rules check` 0 errors. Unrun: none.
4. Remaining issues: none; no expected failures carried.
5. Next-wave inputs: T-04 consumes `AreaRemarksUseCase`, `RemarkReport` and `RemarkView` of `devkit_docs.features.remarks.usecases.area` and `models.remark`; T-05 uses `RemarkSignalNotice`, `RemarkInvalidWarning` and `AreaRemarksUseCase(every_root=True)`. Disposition: release wave 2. No user question.

### Wave 2 / attempt 1 — green

Starting HEAD `93372956f`; observed base `9bdef034ded6c91ff7279804aba07fe91ac9e282`; tasks T-04, T-05.

1. Changes: T-04 `features/evidence/usecases/area.py` (`with_remarks`, `AreaRollup.remarks`, summary `remarks`/`drifted` after `blockers`, `remarks` JSON key before `notices`), `features/evidence/cli/area.py` (`--with-remarks`, `AREA_REMARK` lines after `AREA_BLOCKER`), `tests/integration/features/evidence/test_area_remarks.py` (new) and the summary strings and key lists of `test_area.py`, `test_area_blockers.py`, `test_area_shared.py`. T-05 `features/remarks/usecases/hygiene.py` (new), `pyproject.toml` (`devkit.hygiene` entry `docs-remarks`), `README.md`, `tests/integration/features/remarks/test_hygiene.py` (new). Orchestrator: `uv sync --frozen` reinstalled the editable package; no tracked sync output; `uv.lock` unchanged.
2. Deviations: `AreaRollupUseCase` accepts an injected `AreaRemarksUseCase`; the evidence use case keeps a local `drifted` constant since `remarks.models.remark` is not a public module.
3. Checks: `just lint-check` passed; `just check` 0 errors in every module; `just test-affected --base 9bdef034d` ran `mode=full` (pyproject change), 8070 passed, 4 skipped; `just test devkit-viewer` 137 passed (leaf); `uv run devkit rules check` 0 errors; `uv run devkit sync --check` exit 0; `uv run devkit generated check` stale=0. No e2e test was added or changed.
4. Remaining issues: none; no expected failures.
5. Next-wave inputs: none (final wave). Disposition: complete. No user question.
