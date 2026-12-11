---
id: TASKS-capability-rule-ids-non-ascii
spec: SPEC-capability-rule-ids-non-ascii
plan: PLAN-capability-rule-ids-non-ascii
---

# [TASKS-capability-rule-ids-non-ascii] Explicit ASCII IDs for capability rules with non-ASCII names

- [x] **Task 1**: Parse the explicit-ID suffix into the rule model and the memo, resolve trace names by bold name,
  with unit and integration tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/documents/models/ids.py`,
    `packages/devkit-docs/src/devkit_docs/features/documents/models/model.py`,
    `packages/devkit-docs/src/devkit_docs/features/documents/models/rules.py`,
    `packages/devkit-docs/src/devkit_docs/features/documents/repositories/memo.py`,
    `packages/devkit-docs/src/devkit_docs/features/documents/services/traces.py`,
    `packages/devkit-docs/tests/unit/features/documents/test_rule_ids.py`,
    `packages/devkit-docs/tests/unit/features/documents/test_memo.py`,
    `packages/devkit-docs/tests/unit/features/documents/test_rule_markers.py`,
    `packages/devkit-docs/tests/integration/features/documents/test_memo_index.py`,
    `packages/devkit-docs/tests/integration/features/documents/test_trace_state.py`,
    `packages/devkit-docs/tests/integration/features/documents/test_rule_lookup.py`
  - _Requirements: AC-01, AC-02, AC-03, AC-07_
  - **Verification**: `uv run pytest packages/devkit-docs/tests/unit/features/documents packages/devkit-docs/tests/integration/features/documents`
- [x] **Task 2**: `RULE-capability-rule-ids` reports a malformed suffix, a name without an ASCII slug and shared IDs
  with exact remediations; the rule-lookup and citation fix texts name the explicit ID; citation check of an explicit
  ID, with rule tests
  - **_Boundary**: `packages/devkit-docs/src/devkit_docs/features/governance/usecases/capability_rule_ids.py`,
    `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_reference.py`,
    `packages/devkit-docs/src/devkit_docs/base/errors.py`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids/`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests/test_rule.py`
  - _Requirements: AC-02, AC-04, AC-05, AC-06_
  - **Verification**: `uv run pytest packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids/tests packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests`
- [x] **Task 3**: Contract, decision and guidance: the capabilities, a decision superseding in part
  `ADR-capability-rule-ids`, the rule guides, the `capability-writing` instruction and the capability template
  - **_Boundary**: `docs/capabilities/documents/CAP-DOCS-document-model.md`,
    `docs/capabilities/governance/CAP-GOV-spec-rules.md`,
    `docs/decisions/2026-12/20261211-explicit-rule-ids.md`,
    `docs/decisions/2026-12/20261203-capability-rule-ids.md`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/instructions/capability-writing.md`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/templates/capability.md`,
    `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/guide.md`,
    `.devkit/installation.json` (sync output)
  - _Requirements: AC-08_
  - **Verification**: `uv run devkit rules check` and `uv run devkit sync --check` after `uv run devkit sync`
