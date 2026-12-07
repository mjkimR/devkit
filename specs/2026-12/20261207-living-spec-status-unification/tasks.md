---
id: TASKS-living-spec-status-unification
spec: SPEC-living-spec-status-unification
plan: PLAN-living-spec-status-unification
---

# Task Breakdown: `SPEC-living-spec-status-unification` Unify Living Spec frontmatter statuses and terminal handling

## Phase 1: Document model and format rule

- [x] **Task 1.1**: Kind table statuses, shared Living Spec status helper and trimmed terminal comparison, with tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/features/documents/, packages/devkit-docs/tests/, docs/capabilities/documents/CAP-DOCS-document-model.md, docs/capabilities/documents/CAP-DOCS-document-lookup.md, docs/usecases/documents/UC-find-the-right-documents.md, docs/decisions/
  - _Requirements: AC-03, AC-05_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents/test_kinds.py packages/devkit-docs/tests/integration/features/documents/test_terminal_history.py packages/devkit-docs/tests/integration/features/governance/test_kind_table.py`
- [x] **Task 1.2**: `RULE-spec-format` Living Spec vocabulary, legacy fix, default status and architecture scope, with rule-local tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/features/governance/, packages/devkit-docs/src/devkit_docs/bundles/docs/, packages/devkit-docs/tests/, docs/capabilities/governance/CAP-GOV-spec-rules.md, docs/development/reference/rules.md
  - _Requirements: AC-01, AC-02, AC-03, AC-04_
  - **Verification**: `uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests && uv run devkit rules check docs/architecture`

## Phase 2: Status-aware checks

- [x] **Task 2.1**: Planned entrypoint exemption in `RULE-code-entrypoints`, with tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/features/governance/, packages/devkit-docs/src/devkit_docs/bundles/docs/, docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
  - _Requirements: AC-07_
  - **Verification**: `uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/code_entrypoints/tests`
- [x] **Task 2.2**: Retired links in `RULE-traceability-link`, agreement by status in `RULE-ux-links` and `RULE-ux-coverage`, with tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/features/governance/, packages/devkit-docs/src/devkit_docs/bundles/docs/
  - _Requirements: AC-09, AC-10, AC-11_
  - **Verification**: `uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/traceability_link/tests packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_links/tests packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_coverage/tests`
- [x] **Task 2.3**: `RULE-cli-contract` skips planned and retired Markdown, with tests
  - **_Boundary**: packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/, packages/devkit/tests/, docs/development/reference/rules.md
  - _Requirements: AC-08_
  - **Verification**: `uv run pytest packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/tests`
- [x] **Task 2.4**: Planned capability rule status in `devkit docs evidence` and `devkit docs show`, with tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/features/evidence/, packages/devkit-docs/tests/, docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - _Requirements: AC-06_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/evidence packages/devkit-docs/tests/integration/features/evidence`
- [x] **Task 2.5**: Release handbook coverage by status, with tests
  - **_Boundary**: scripts/handbook.py, tools/devkit-dev/, docs/capabilities/delivery/CAP-DLV-release-handbook.md
  - _Requirements: AC-12_
  - **Verification**: `uv run pytest tools/devkit-dev/tests/integration/test_handbook_script.py`

## Phase 3: Viewer and bundle guidance

- [x] **Task 3.1**: Viewer retired filter and status labels for every Living Spec kind, with frontend tests and rebuilt assets
  - **_Boundary**: packages/devkit-viewer/, docs/capabilities/viewer/CAP-VIEW-repository-viewer.md, docs/ux/viewer/UX-browse-formal-documents.md
  - _Requirements: AC-13_
  - **Verification**: `just viewer lint && just viewer check && just viewer test && just viewer build`
- [x] **Task 3.2**: `docs` bundle templates, seed, constitution, writing instructions and package README name the Living Spec statuses, with template tests
  - **_Boundary**: packages/devkit-docs/src/devkit_docs/bundles/docs/, packages/devkit-docs/README.md, packages/devkit-spec/tests/, packages/devkit-docs/tests/, .devkit/installation.json (sync output)
  - _Requirements: AC-14_
  - **Verification**: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_ux_guidance.py`
