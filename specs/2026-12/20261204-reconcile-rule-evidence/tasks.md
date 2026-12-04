---
id: TASKS-reconcile-rule-evidence
spec: SPEC-reconcile-rule-evidence
plan: PLAN-reconcile-rule-evidence
---

# Task Breakdown: `SPEC-reconcile-rule-evidence` Item-level reconcile check for planned-to-implemented rules

## Phase 1: Bundle guidance

- [x] **Task 1.1**: The `spec-sync` item-level evidence check and the `reconcile-reviewer` P2 finding, synced
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md`, `.devkit/installation.json` (sync output), `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py` (scope extension: its reimplementability class test counts every P item of reconcile-reviewer step 2, so it is scoped to the nested list, and it gains the contract test of the AC-01 and AC-02 text)
  - _Requirements: AC-01, AC-02, AC-05_
  - **Verification**: `uv run devkit sync --check`, `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`
- [x] **Task 1.2**: The `drift-reconciliation` per-rule review paragraph
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md`
  - _Requirements: AC-03, AC-05_
  - **Verification**: `uv run devkit rules check --phase hygiene`

## Phase 2: Living Spec

- [x] **Task 2.1**: `CAP-DLV-delivery-workflows` rule 15 and `CAP-DLV-drift-reconciliation` section 3 rules 2 and 3
  - **_Boundary**: `docs/capabilities/delivery/`, `docs/capabilities/harness/CAP-HARN-agent-guidance.md` (scope extension: its spec-sync skill row restates the commands of the reconcile step that CAP-DLV-delivery-workflows rule 15 now extends with docs evidence)
  - _Requirements: AC-04_
  - **Verification**: `uv run devkit rules check --ci --base 82e5d88a4`
