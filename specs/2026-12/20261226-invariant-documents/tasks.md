---
id: TASKS-invariant-documents
spec: SPEC-invariant-documents
plan: PLAN-invariant-documents
---

# Task Breakdown: `SPEC-invariant-documents` Collect behavior rules in invariant documents

Contract-marked tests name rules, so each task's capability documents land with it. The orchestrator writes them.

## Wave 1

- [ ] [T-01] The kind in the document model, the lookup and the document rules
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/`, `packages/devkit-docs/src/devkit_docs/features/governance/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/`, `packages/devkit-docs/tests/unit/features/documents/`, `packages/devkit-docs/tests/integration/features/documents/`, `packages/devkit-docs/tests/integration/features/governance/`, `docs/behavior/capabilities/documents/CAP-DOCS-document-model.md`, `docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md`, `docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md`
  - _Requirements: AC-01, AC-02, AC-03, AC-15_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents packages/devkit-docs/tests/integration/features/governance packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules_
- [ ] [T-02] Evidence, `docs show` and the area rollup for rules of both kinds
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/src/devkit_docs/adapters/`, `packages/devkit-docs/tests/unit/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/`, `packages/devkit-docs/tests/integration/adapters/`, `docs/behavior/capabilities/documents/CAP-DOCS-contract-evidence.md`
  - _Requirements: AC-04, AC-05_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/evidence packages/devkit-docs/tests/integration/features/evidence packages/devkit-docs/tests/integration/adapters_
- [ ] [T-03] Listing and linking of the kind in the viewer
  - **_Boundary**: `extensions/devkit-viewer/`, `docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md`
  - _Requirements: AC-01_
  - _Depends-On: none_
  - _Exit-Check: just viewer check_
  - _Exit-Check: just viewer test_

## Wave 2

- [ ] [T-04] The model command, its record and `RULE-invariant-model`
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/invariant_models/`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/config.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/invariant_model.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/invariant_model/`, `packages/devkit-docs/src/devkit_docs/cli.py`, `packages/devkit-docs/tests/unit/features/invariant_models/`, `packages/devkit-docs/tests/integration/features/invariant_models/`, `packages/devkit-docs/tests/integration/features/documents/test_config_template.py`, `docs/behavior/capabilities/documents/CAP-DOCS-invariant-models.md`, `docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md`, `docs/system/designs/documents/DESIGN-invariant-model-record/`
  - _Requirements: AC-06, AC-07, AC-08, AC-09, AC-15_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/unit/features/invariant_models packages/devkit-docs/tests/integration/features/invariant_models packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/invariant_model_
- [ ] [T-05] The writing guidance and the ownership split in the `docs` bundle
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/invariant-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/domain-writing.md`, `packages/devkit-docs/tests/integration/bundles/docs/`, `docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md`, `docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md`
  - _Requirements: AC-10_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles_
- [ ] [T-06] The wording for rules of both kinds in the `development` bundle and the delivery documents
  - **_Boundary**: `packages/devkit-development/src/devkit_spec/`, `packages/devkit-development/src/devkit_adaptive/`, `packages/devkit-development/tests/`, `docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md`, `docs/behavior/capabilities/delivery/CAP-DLV-proposal-planning.md`, `docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md`, `docs/behavior/capabilities/traceability/CAP-TRACE-code-entrypoints.md`
  - _Requirements: AC-10, AC-13_
  - _Depends-On: T-01_
  - _Exit-Check: uv run pytest packages/devkit-development/tests/integration/bundles_
- [ ] [T-07] The fetch script, its recipe and the CI job
  - **_Boundary**: `scripts/`, `justfile`, `.github/workflows/ci.yml`, `docs/reference/development/ci-cd.md`, `docs/reference/development/setup.md`, `tools/devkit-dev/tests/integration/test_fetch_tlc_script.py` (scope extension: tests of repository scripts live beside test_handbook_script.py in this mirror)
  - _Requirements: AC-07, AC-14_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest tools/devkit-dev/tests/integration/test_fetch_tlc_script.py_

## Wave 3

- [ ] [T-08] `INV-request-ownership`, its model and the moved statements
  - **_Boundary**: `docs/`, `packages/devkit-docs/tests/integration/package/`
  - _Requirements: AC-11, AC-13, AC-14_
  - _Depends-On: T-01, T-02, T-04, T-05, T-06, T-07_
  - _Exit-Check: uv run devkit docs model check INV-request-ownership_
  - _Exit-Check: uv run devkit rules check_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected_
- [ ] [T-09] The 23 rules and the change identifier in the instructions
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/shared-backlog.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_shared_backlog.py`, `packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec/references/proposals-catalog.md`
  - _Requirements: AC-12_
  - _Depends-On: T-05, T-06_
  - _Exit-Check: uv run pytest packages/devkit-docs/tests/integration/bundles/docs/test_shared_backlog.py_

## Wave handoffs
