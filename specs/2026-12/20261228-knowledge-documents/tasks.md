---
id: TASKS-knowledge-documents
spec: SPEC-knowledge-documents
plan: PLAN-knowledge-documents
---

# Task Breakdown for `SPEC-knowledge-documents`

## Wave 1

- [x] [T-01] Add the document kind, entries, references, shared lookup and memo codec
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/memo.py`, `packages/devkit-docs/src/devkit_docs/base/errors.py`, `packages/devkit-docs/tests/unit/features/documents/test_kinds.py`, `packages/devkit-docs/tests/unit/features/documents/test_parse.py`, `packages/devkit-docs/tests/unit/features/documents/test_memo.py`, `packages/devkit-docs/tests/unit/features/documents/test_rule_markers.py`, `packages/devkit-docs/tests/unit/features/documents/test_knowledge.py`, `packages/devkit-docs/tests/integration/features/documents/test_memo_index.py`, `packages/devkit-docs/tests/integration/features/documents/test_index.py`, `docs/behavior/capabilities/documents/CAP-DOCS-document-model.md`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/unit/features/documents/test_knowledge.py_

- [x] [T-02] Ship knowledge templates and ownership guidance
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_knowledge_templates.py`, `packages/devkit-docs/README.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`, `packages/devkit-docs/tests/integration/bundles/docs/test_formal_doc_checkpoints_guidance.py`, `docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/bundles/docs/test_knowledge_templates.py_

## Wave 2

- [x] [T-03] List by topic, resolve and page entry references, keep search reads non-writing
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/search.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/browse.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/supersession.py`, `packages/devkit-docs/tests/integration/features/documents/test_rule_lookup.py`, `packages/devkit-docs/tests/integration/features/documents/test_search_memo.py`, `packages/devkit-docs/tests/integration/features/documents/test_knowledge_lookup.py`, `packages/devkit-docs/README.md`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/features/documents/test_knowledge_lookup.py_

- [x] [T-04] Show knowledge and isolate test collection
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/test_show.py`, `packages/devkit-docs/tests/integration/features/evidence/test_knowledge_show.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/features/evidence/test_knowledge_show.py_

- [x] [T-05] Check knowledge placement, header, entry grammar, summaries and evidence
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/services/`, `packages/devkit-docs/src/devkit_docs/features/documents/__init__.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/spec_format.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_summary.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/`, `packages/devkit-docs/tests/integration/features/governance/test_knowledge_format.py`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/features/governance/test_knowledge_format.py_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/tests_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests_

- [x] [T-06] Check source references, preserve fragments on repair and guard lost targets
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/knowledge_reference_change.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/rewrite.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/knowledge_reference_change/`, `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/knowledge_reference_change/tests`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/knowledge_reference_change/tests_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests_

- [x] [T-07] Project entry targets and changes through graph detail
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/graph_changes.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/graph_page.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph_changes.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph_detail.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/cypher.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/cypher.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_changes.py`, `packages/devkit-docs/tests/integration/features/documents/test_knowledge_graph.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/features/documents/test_knowledge_graph.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/e2e_
  - _Exit-Check: uv run devkit rules check_

## Wave handoffs

### Wave 1 / attempt 1 — green

Starting HEAD `190311298c65bd90fdccf28e3066b904e41370b1`. Observed base `724d92e9d4f0717cf7d89873628978c4d8d9db47`. Tasks T-01 and T-02.

1. T-01 added knowledge parsing, lookup, diagnostics and memo v6 in the declared models, repositories, errors and tests.
   T-02 delivered both templates, bundle context, ownership guidance, README and their tests.
   The orchestrator documented both diagnostic codes in `CAP-DOCS-document-model` for the code inventory and aligned `CAP-DOCS-documentation-ownership` for the linked contract test.
   `.devkit/installation.json` (sync output). The index and HEAD stayed fixed during parallel edits.
   Union inspection cannot attribute edits within a sibling assignment.
2. Expanded the listed tests within devkit-docs for the strict wire layout, template inventory and ownership parity.
   The CLI example moves to T-03 because the example check requires the live flag. Reserved graph presentation for T-07.
3. Both task exits passed, as did lint, type, affected unit and integration tests (5,859 passed, one skipped), sync and targeted rules.
   Corrected the nullable recovery field assertion, class remedy and documented codes after the initial checks. No E2E file changed.
4. No remaining failures. T-03 owns the README command sample.
5. Release T-03 through T-07 against the shared index and memo context. No decision needed.

### Wave 2 / attempt 1 — green

Starting HEAD `8814b08babcfa5884c25a07f71b2ac3d58357a61`. Observed base `724d92e9d4f0717cf7d89873628978c4d8d9db47`. Tasks T-03, T-04, T-05, T-06 and T-07.

1. T-03 changed commands, browse, search, supersession, README and lookup tests.
   T-04 changed both show modules and tests. T-05 changed governance services, ID, summary and format rules with their tests.
   T-06 changed reference checks, rewrite, the companion rule, manifest and tests. T-07 changed graph projection,
   models, comparison, presentation and tests. `.devkit/installation.json` (sync output).
   HEAD and index were unchanged during parallel edits. Union checks cannot attribute sibling-path edits.
2. T-03 includes supersession for read isolation on an invalid knowledge argument to `refs --supersedes`.
   The orchestrator exposed parser functions in the documents feature API for T-05 and T-06 to avoid private imports.
   Graph comparisons use the existing side reason for entry failures. No Cypher field change.
3. All declared exits passed, including lint, type checks, affected tests (5,979 passed, one skipped), selective E2E (127 passed), docs E2E, source and deployed rule tests,
   repository rules and sync. The paired pivot CLI exercise verified display edits, promotion and a topic move.
4. T-03 restored the README example. No deferred deliverables or expected failures remain.
5. Submit the combined range for independent review. No scope or decision change requested.

### Wave 1 / attempt 2 — green

Starting HEAD `e683a7e948783121d7f3ff8156b690e1d3fe676f`. Observed base `724d92e9d4f0717cf7d89873628978c4d8d9db47`. Task T-01.

1. T-01 separates CLI argument splitting in ids.py from delimiter checks in markdown.py and adds unit cases in test_knowledge.py.
2. The reviewer found malformed keys bypassing parent resolution. Keep Markdown span recognition strict.
3. Both task exits, lint, type, affected unit and integration tests and repository rules passed. No E2E file changed.
4. T-03 and T-04 will check CLI errors, T-04 evidence line alignment, T-05 ports and T-06 enclosing syntax. No expected failures carried.
5. Recheck the second wave against the revised splitter.

### Wave 2 / attempt 2 — green

Starting HEAD `14e1b460d6941d446db3bf020641e463cbd59bae`. Observed base `724d92e9d4f0717cf7d89873628978c4d8d9db47`. Tasks T-03, T-04, T-05, T-06 and T-07.

1. T-03 and T-04 added CLI argument cases. T-04 aligned show.py with Markdown line boundaries.
   T-05 validated deferred port errors in knowledge.py. T-06 used enclosing declaration spans in
   knowledge_reference_change.py. Extended both rule suites. `.devkit/installation.json` (sync output).
2. Structural changes can remove an address without touching the scalar or heading.
   Include the field, header or visibility context in the before-side span when needed.
3. Rechecked every task exit, affected tests, selective E2E, docs E2E, lint, type, wheel, sync,
   both source and managed rules, full rules and the populated pivot exercise. All passed.
4. The four review findings have regression coverage. No deferred work or remaining failures.
5. Close the review and reflect the contracts. No scope change needed.
