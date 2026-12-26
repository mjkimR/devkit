---
id: TASKS-invariant-documents
spec: SPEC-invariant-documents
plan: PLAN-invariant-documents
---

# Task Breakdown: `SPEC-invariant-documents` Collect behavior rules in invariant documents

Contract-marked tests name rules, so each task's capability documents land with it. The orchestrator writes them.

## Wave 1

- [x] [T-01] The kind in the document model, the lookup and the document rules
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/src/devkit_docs/features/governance/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/`, `packages/devkit-docs/tests/unit/features/documents/`, `packages/devkit-docs/tests/integration/features/documents/`, `packages/devkit-docs/tests/integration/features/governance/`, `docs/behavior/capabilities/documents/CAP-DOCS-document-model.md`, `docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md`, `docs/direction/invariants/delivery/INV-request-ownership.md`, `docs/decisions/records/2026-12/20261226-invariant-documents.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-15_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents packages/devkit-docs/tests/integration/features/governance packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules_
- [x] [T-02] Evidence, `docs show` and the area rollup for rules of both kinds
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/src/devkit_docs/adapters/`, `packages/devkit-docs/tests/unit/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/integration/adapters/`, `docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/evidence packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/integration/adapters_
- [x] [T-03] Listing and linking of the kind in the viewer
  - **_Boundary**: `extensions/devkit-viewer/`, `docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md`, `docs/behavior/ux/viewer/UX-formal-document-relations.md` (scope extension: restates CAP-VIEW-repository-viewer#support-inventory for the new kind), `docs/behavior/usecases/viewer/UC-read-formal-document.md` (scope extension: restates CAP-VIEW-repository-viewer#support-inventory for the new kind)
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: just viewer check_
  - _Exit-Check: just viewer test_

## Wave 2

- [x] [T-04] The model command, its record and `RULE-invariant-model`
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/invariant_models/`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/config.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/invariant_model.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/invariant_model/`, `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/tests/unit/features/invariant_models/`, `packages/devkit-docs/tests/integration/features/invariant_models/`, `packages/devkit-docs/tests/integration/features/documents/test_config_template.py`, `docs/behavior/capabilities/documents/CAP-DOCS-invariant-models.md`, `docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md`, `docs/system/designs/documents/DESIGN-invariant-model-record/`
  - _Requirements: AC-06, AC-07, AC-08, AC-09, AC-15_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/invariant_models packages/devkit-docs/tests/integration/features/invariant_models packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/invariant_model_
- [x] [T-05] The writing guidance and the ownership split in the `docs` bundle
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/invariant-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/domain-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/`, `docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md`, `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`
  - _Requirements: AC-10_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles_
- [x] [T-06] The wording for rules of both kinds in the `development` bundle and the delivery documents
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/`, `packages/devkit-development/src/devkit_adaptive/`, `packages/devkit-development/tests/`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/behavior/capabilities/traceability/CAP-TRACE-code-entrypoints.md`
  - _Requirements: AC-10, AC-13_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles_
- [x] [T-07] The fetch script, its recipe and the CI job
  - **_Boundary**: `scripts/`, `justfile`, `.github/workflows/ci.yml`, `docs/reference/development/ci-cd.md`, `docs/reference/development/setup.md`, `tools/devkit-dev/tests/integration/test_fetch_tlc_script.py` (scope extension: tests of repository scripts live beside test_handbook_script.py in this mirror)
  - _Requirements: AC-07, AC-14_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest tools/devkit-dev/tests/integration/test_fetch_tlc_script.py_

## Wave 3

- [x] [T-08] `INV-request-ownership`, its model and the moved statements
  - **_Boundary**: `docs/`, `packages/devkit-docs/tests/integration/package/`, `docs/system/designs/documents/DESIGN-choice-identity/design.md` (scope extension: restates CAP-DOCS-document-lookup#choice-selection for a followed document without a choice)
  - _Requirements: AC-11, AC-13, AC-14_
  - _Depends-On: T-01, T-02, T-04, T-05, T-06, T-07_
  - _Exit-Check: uv run devkit docs model check INV-request-ownership_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
- [x] [T-09] The 23 rules and the change identifier in the instructions
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/shared-backlog.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_shared_backlog.py`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/proposals-catalog.md`
  - _Requirements: AC-12_
  - _Depends-On: T-05, T-06_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_shared_backlog.py_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `fc09efb64`; observed base `main` at `1de8e414b` (merge base); tasks T-01, T-02, T-03.

1. Changes by file and task: T-01 (orchestrator) kind table, ID grammar, relation field and support checks, with the capability texts; T-02 `features/evidence/`, `adapters/pytest_plugin.py`; T-03 `frontend/src/`, rebuilt page. `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: `INV-request-ownership` lands now with `status: planned`, because the accepted ADRs and the blueprint cite it and `RULE-document-reference` refuses the commit otherwise; T-08 completes it and sets it active. The kind row stands last and not after `CAP`, so the order of the earlier kinds stays. A replaced rule keeps its old name. The rollup JSON also keeps an invariant document in `documents`, so present readers lose nothing.
3. Checks: `just test-affected` 5392 passed; `just lint-check`, `just check`, `uv run devkit rules check` passed; `just viewer lint`, `check`, `test` (301) and `build` passed; viewer Python tests 139 passed. Not run: a browser check of the viewer, because no screen changed and the leaf has no browser.
4. Remaining issues: none. The viewer links no rule citation of either kind, as before.
5. Next-wave inputs: `definition(kind).rules`; support files of an invariant document are found by `role_artifacts.support_of`; the subject section is the H2 `Subject` with an optional number.

### Wave 2 / attempt 1 — green

Starting HEAD `3a712eeb0`; observed base `main` at `1de8e414b` (merge base); tasks T-04, T-05, T-06, T-07.

1. Changes by file and task: T-04 `features/invariant_models/`, `RULE-invariant-model`, `[tool.docs.models]`; T-05 `invariant-writing`, the `invariant` template, the ownership split and, edited by the orchestrator, `decision-writing`, `usecase-writing`, `architecture-writing`, `templates/decision.md` and `seed/docs/README.md`, which still named the capability as the only owner; T-06 the wording for both kinds, the planned-rule hygiene, the session rule and the `spec-sync` exception; T-07 `scripts/fetch_tlc.py`, `scripts/models_check.sh`, two recipes and the CI job. Manual registration in `.devkit/architecture.toml`. `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: the orchestrator also wrote `docs/README.md`, the glossary, `ARCH-05-2-components`, `ARCH-04-1-ecosystem-boundaries`, the two use cases, the reference page and the trace repairs of the two ADRs now, because they describe what this wave adds. A violated action property counts as `temporal`, because it is a violated entry of `PROPERTIES`. Two glossary remarks left `living-spec-writing`, whose tested size limit had seven bytes left; `CAP-DOCS-document-search` owns what search reads.
3. Checks: `just test-affected --base HEAD` ran in full mode: 10787 passed, 1 failed, a test row that contradicted the action property change; the row is corrected and its file passes (111). `just lint-check`, `just check` and `uv run devkit rules check` passed. Real TLC runs of four configurations gave the expected results. Not run: the real download of `fetch_tlc.py`, by order; the CI job on a runner.
4. Remaining issues: none carried. Outside the write scope, for the final record: `code-sweep` reviews only capability rules, and two comments in `devkit-dist` and `devkit-agt` say "capability rule".
5. Next-wave inputs: `just models-check` and the CI job need the pin and the model of T-08.

### Wave 3 / attempt 1 — green

Starting HEAD `d55e041d8`; observed base `main` at `1de8e414b` (merge base); tasks T-08, T-09.

1. Changes by file and task: T-08 `INV-request-ownership` active with 67 rules, its model moved out of the materials with `model.toml` and `record.json`, the 14 moved rules and every hunk of `request-ownership-moves.diff` applied to the present texts, citations, `DESIGN-proposal-handoff` with the trailer format; the choice lookup treats a followed document without a choice as no gap. T-09 `shared-backlog` with the 23 rules, `proposals-catalog.md`. Manual edits of the orchestrator: `[tool.docs.models]` in `.devkit/config.toml`, one sentence in `AGENTS.md`. `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: MAT-request-ownership-rules is deleted, because its text is the document now. `Decisions.tla` gains one ASSUME, so an undecided or conflicting cell fails the run and is not only printed. 52 rules are in `model`, 15 in `uncovered`, by the classification that `Decisions.tla` already holds. The fix in `features/documents/services/choices.py` was not planned: a capability that follows a document without a choice declaration got `DOCS_CHOICES_INCOMPLETE`.
3. Checks: `uv run devkit docs model check INV-request-ownership` 54 of 54 as expected in 139 s; `uv run devkit rules check`, `just lint-check`, `just check` passed; `just test-affected` ran in full mode: 10793 passed, 4 skipped; `just test-affected --tier e2e` passed; `just viewer lint`, `check` and `test` passed.
4. Remaining issues: none carried.
5. Next-wave inputs: none; review follows.

### Wave 3 / attempt 2 — green

Starting HEAD `d762c73da`; observed base `main` at `1de8e414b` (merge base); tasks T-08, T-09.

1. Changes by file and task: the fixes of `review-01` and `reconcile-check-01` across the paths of all tasks; `sdd-depth` moved from `model` to `uncovered` (51 and 16 rules), `INV-request-ownership#returned-is-inactive` states that a returned attempt's own prerequisites are not live; three feedback files. `.devkit/installation.json` (sync output).
2. Plan deviations and reasons: `worktree.md.jinja` of the `spec` skill names the claim of a draft at the start of Planning, because its "Push nothing" contradicted the settled claim.
3. Checks: `just test-affected` full mode 10799 passed, 4 skipped; `just test-affected --tier e2e` 495 passed, 13 skipped; `just lint-check`, `just check`, `uv run devkit rules check --ci --base 2ce1b75d8`, `uv run devkit rules check -p hygiene` (no error, five length warnings), `uv run devkit sync --check`, `uv run devkit generated check`, `uv run devkit docs evidence --strict` and `just models-check` (54 of 54) passed; `just viewer lint`, `check` and `test` passed. Not run: the download of `fetch_tlc.py`, the CI job and a browser check.
4. Remaining issues: `FB-session-work-for-a-claimed-draft`, `FB-reader-misses-history-of-a-conflict` and `FB-capability-only-rule-reviews-outside-docs` carry the follow-ups.
5. Next-wave inputs: none.
