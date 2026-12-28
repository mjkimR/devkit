---
id: TASKS-knowledge-documents
spec: SPEC-knowledge-documents
plan: PLAN-knowledge-documents
---

# Task Breakdown for `SPEC-knowledge-documents`

## Wave 1

- [ ] [T-01] Add the document kind, entries, references, shared lookup and memo codec
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/memo.py`, `packages/devkit-docs/src/devkit_docs/base/errors.py`, `packages/devkit-docs/tests/unit/features/documents/test_kinds.py`, `packages/devkit-docs/tests/unit/features/documents/test_parse.py`, `packages/devkit-docs/tests/unit/features/documents/test_memo.py`, `packages/devkit-docs/tests/unit/features/documents/test_knowledge.py`, `packages/devkit-docs/tests/integration/features/documents/test_memo_index.py`, `packages/devkit-docs/tests/integration/features/documents/test_index.py`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/unit/features/documents/test_knowledge.py_

- [ ] [T-02] Ship knowledge templates and ownership guidance
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/living-spec-writing.md`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/AGENTS.md`, `packages/devkit-docs/tests/integration/bundles/docs/test_knowledge_templates.py`, `packages/devkit-docs/README.md`
  - _Requirements: AC-02_
  - _Depends-On: none_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/bundles/docs/test_knowledge_templates.py_

## Wave 2

- [ ] [T-03] List by topic, resolve and page entry references, keep search reads non-writing
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/cli/`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/browse.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/search.py`, `packages/devkit-docs/tests/integration/features/documents/test_rule_lookup.py`, `packages/devkit-docs/tests/integration/features/documents/test_search_memo.py`, `packages/devkit-docs/tests/integration/features/documents/test_knowledge_lookup.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/features/documents/test_knowledge_lookup.py_

- [ ] [T-04] Show knowledge and isolate test collection
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/evidence/`, `packages/devkit-docs/tests/integration/features/evidence/test_show.py`, `packages/devkit-docs/tests/integration/features/evidence/test_knowledge_show.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/features/evidence/test_knowledge_show.py_

- [ ] [T-05] Check knowledge placement, header, entry grammar, summaries and evidence
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/services/`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/id_convention.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/spec_format.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_summary.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/`, `packages/devkit-docs/tests/integration/features/governance/test_knowledge_format.py`
  - _Requirements: AC-01, AC-02_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/features/governance/test_knowledge_format.py_

- [ ] [T-06] Check source references, preserve fragments on repair and guard lost targets
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py`, `packages/devkit-docs/src/devkit_docs/features/governance/usecases/knowledge_reference_change.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/rewrite.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/knowledge_reference_change/`, `packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`, `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/knowledge_reference_change/tests`
  - _Requirements: AC-01, AC-02, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/knowledge_reference_change/tests_

- [ ] [T-07] Project entry targets and changes through graph detail
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/services/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/graph_changes.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/graph_page.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph_changes.py`, `packages/devkit-docs/src/devkit_docs/features/documents/usecases/graph_detail.py`, `packages/devkit-docs/src/devkit_docs/features/documents/services/cypher.py`, `packages/devkit-docs/src/devkit_docs/features/documents/repositories/cypher.py`, `packages/devkit-docs/tests/integration/features/documents/test_graph_changes.py`, `packages/devkit-docs/tests/integration/features/documents/test_knowledge_graph.py`
  - _Requirements: AC-01, AC-03_
  - _Depends-On: T-01, T-02_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/integration/features/documents/test_knowledge_graph.py_
  - _Exit-Check: just lint-check_
  - _Exit-Check: just check_
  - _Exit-Check: just test-affected --base main_
  - _Exit-Check: uv run pytest -q packages/devkit-docs/tests/e2e_
  - _Exit-Check: uv run devkit rules check_
