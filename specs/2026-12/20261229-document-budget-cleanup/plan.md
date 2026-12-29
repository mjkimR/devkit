---
id: PLAN-document-budget-cleanup
spec: SPEC-document-budget-cleanup
---

# Plan for `SPEC-document-budget-cleanup`

## 1. Constitution & Invariant Review

- AC-01 follows `ADR-documentation-purpose` §4 and the documents-in-development Intent, Priority and Ask first.
  `CAP-DOCS-documentation-ownership#observable-contract` keeps guarantees with their readers.
  Preserve the owners’ sections 3 and 4, including every condition affecting callers.
- AC-02 follows the assigned historical limits and `RULE-file-length` §§3–5. Exact paths preserve the
  review trail without exempting future work. No change to `INV-request-ownership` or accepted decisions.

## 2. Architecture Overview & Impact

US-1 keeps `CAP-DLV-delivery-workflows`, `CAP-DOCS-document-lookup`, `CAP-DOCS-document-model`
and `CAP-GOV-spec-rules` as the authorities. Shorten introductions and duplicated syntax first.
Then revise verbose rules in place. Keep the meaning of each rule available through its own lookup.
US-2 uses existing per-path byte ceilings for the three completed records only.

No change to runtime, storage, identities, domain terms, recovery or operators' actions. The architecture
search for file length and byte limits found a separate playbook budget in `ARCH-08-2-resource-taxonomy`.
No structural change or new design, domain or operations statement follows from these editorial edits
or the repository-local values of existing configuration keys.

## 6. Verification & Test Plan

- AC-01 baseline at a258cf549: 79,072 / 77,795 / 75,064 / 73,208 raw bytes in owner order.
  Compare sizes and all 338 parsed rules with that snapshot. Compare `uv run devkit docs show` JSON
  including status, links, tests, decisions and entrypoints, allowing prose and line locations to change.
  Inspect the diff for semantic and reference equivalence.
- AC-02 baseline at the same commit: seven hygiene warnings. Compare historical blobs with Git.
  Check `uv run devkit rules explain RULE-file-length` for exact limits 204877 and 173378 on the
  grouped-docs reconcile and target inventories, and 77722 on the ADR locations reconcile inventory.
  Run `uv run devkit rules check -p hygiene`, expecting no length finding.
- Both: `just lint-check`, `just check`, `just test-affected --base main --tier all`,
  `uv run devkit rules check --ci --base main` and `git diff --check main..HEAD`.
