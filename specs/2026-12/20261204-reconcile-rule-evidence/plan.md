---
id: PLAN-reconcile-rule-evidence
spec: SPEC-reconcile-rule-evidence
---

# Technical Plan: `SPEC-reconcile-rule-evidence` Item-level reconcile check for planned-to-implemented rules

## 1. Constitution & Invariant Review

None. No source, import edge, code or check changes; `.devkit/architecture.toml` and `RULE-reconcile-contract` are
untouched. The change builds on `ADR-collected-rule-evidence` and `ADR-rule-markers` as accepted. Bundle text cites
no repository document ID (`agent-asset-writing`).

## 2. Architecture Overview & Impact

- Target Area: capabilities/delivery/

| Component | Change | AC |
| --- | --- | --- |
| `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-sync/SKILL.md` | Exact text 1 as a nested item under step 1's "Planned rules" sub-bullet. | AC-01 |
| `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/reconcile-reviewer.md` | Exact text 2 as a step 2 item right after the nested reimplementability items. | AC-02 |
| `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md` | Exact text 3 as a paragraph after §2's first paragraph. | AC-03 |
| `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md` | Rule 15: the implementer's check and the reviewer's `P2` finding. | AC-04 |
| `docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md` | Section 3 rules 2 and 3: per-rule review, planned rules as direction, untested rule as coverage gap. | AC-04 |
| `devkit sync` outputs | Projected copies of the changed spec bundle assets, if the project selects them. | AC-05 |

## 3. Component & Interface Design

Interfaces used, all on the base: `devkit docs refs SPEC-<slug> --direction in` (delivered planned rules),
`devkit docs evidence <capability ID>... --uncovered` (`CAP-DOCS-contract-evidence`; one pytest collection, no
results read) and its codes `EVIDENCE_PLUGIN_DISABLED`, `EVIDENCE_COLLECTION_UNAVAILABLE`,
`EVIDENCE_COLLECTION_FAILED`. The finding is an ordinary `reconcile-check` finding with `severity: P2`, waivable with
a reason through the existing review loop.

## 4. Error Handling & Edge Cases

- Collection unavailable or failed: the check is skipped and named in the summary; reconcile is never blocked.
- A delivered rule that no test can observe (agent guidance text): the `reconcile.md` body states why, and its
  computed status stays `unverified`.

Design, domain and operations: unaffected; no persisted format, domain term or operational route changes.

## 5. Verification & Test Plan

- AC-01, AC-02: `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`, a
  `contract` test of `CAP-DLV-delivery-workflows` rule 15; its reimplementability class test is scoped to the nested
  items so the new step 2 item is not counted as a fifth class.
- AC-03: exact-text search of the playbook and review against the spec's exact text 3.
- AC-04: `uv run devkit rules check --ci --base 82e5d88a4`.
- AC-05: `uv run devkit rules check --phase hygiene` on the three assets, the `agent-asset-writing` ID scan of the
  added text, `uv run devkit sync --check`, `git diff --check`.
- Gates: `just test-affected --base 82e5d88a4`, `devkit workflow envelope check --unit <dir>`.
