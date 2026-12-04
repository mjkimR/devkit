---
id: TASKS-reconcile-rule-evidence
spec: SPEC-reconcile-rule-evidence
plan: PLAN-reconcile-rule-evidence
---

# Task Breakdown: `SPEC-reconcile-rule-evidence` Item-level reconcile check for planned-to-implemented rules

## Phase 1: Bundle guidance

- [x] **Task 1.1**: The `spec-sync` item-level evidence check and the `reconcile-reviewer` P2 finding, synced
  - **_Boundary**: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md`, `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md`, `.devkit/installation.json` (sync output)
  - _Requirements: AC-01, AC-02, AC-05_
  - **Verification**: `uv run devkit sync --check`
- [x] **Task 1.2**: The `drift-reconciliation` per-rule review paragraph
  - **_Boundary**: `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md`
  - _Requirements: AC-03, AC-05_
  - **Verification**: `uv run devkit rules check --phase hygiene`

## Phase 2: Living Spec

- [x] **Task 2.1**: `CAP-DLV-delivery-workflows` rule 15 and `CAP-DLV-drift-reconciliation` section 3 rules 2 and 3
  - **_Boundary**: `docs/capabilities/delivery/`
  - _Requirements: AC-04_
  - **Verification**: `uv run devkit rules check --ci --base 82e5d88a4`
