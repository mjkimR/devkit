---
reconcile_id: REC-decision-discovery
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-decision-discovery.md
    resolution: modified
formal_docs:
  design: "none: The guidance uses existing graph, choices and search interfaces and stores no lookup result."
  domain: "none: The original human decision still defines authority and scope, including for unadopted records."
  operations: "none: Missing sources still require reporting the gap and preserving the commitment."
---

# Reconciliation for `SPEC-decision-discovery`

At `f1c2b82a0`, the shipped changes cover the five drafts in `PROP-decision-discovery-target`.

- `CAP-DOCS-documentation-ownership#evidence-for-applicability` and
  `CAP-DOCS-documentation-ownership#limits-of-a-negative-finding` cover the clause and verified scope
  checks in `intent-writing` and the shared reference. Existing rules keep authority over conflicting sources.
- `CAP-HARN-agent-guidance#discovery-by-effect` covers the entry, role, subject and unadopted Intent checks.
  `CAP-HARN-agent-guidance#incomplete-discovery` covers gaps including later pages and partial replacements.
  `CAP-HARN-agent-guidance#supplementary-search` covers all three shipped commands. The two integration
  test files and `PLAN-decision-discovery` record the automated and manual checks.
- `ADR-decision-discovery` §4 now cites those five rules. No decision or planned marker changed.

The diff changes guidance and tests only. The search and graph components of `ARCH-05-2-components` keep
their interfaces and ordering. No design artifact or persisted format changed. The grant in
`ADR-adaptive-host-discretion` §4 and the role exception in `CAP-DLV-proposal-planning#moonshot-brief`
still apply. The domain meaning of a commitment and the recovery for a missing source in
`CAP-DOCS-documentation-ownership#missing-source` stay intact. No use case goal, screen or operational
response changed. No deferred work or source feedback was carried into this Unit.

Entrypoint derivation confirmed all three guidance sources at their own owners. The seven additional
pairs were test files or sources of the other bundle. Neither is an entrypoint for the proposed owner.
