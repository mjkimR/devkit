---
reconcile_id: REC-direct-scout-discovery
status: resolved
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-decision-context.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-decision-discovery.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-direct-scout-discovery.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-sdd-delegation-depth.md
    resolution: modified
  - file: docs/direction/intents/delivery/direct-scout-discovery.md
    resolution: modified
  - file: docs/direction/intents/delivery/sdd-delegation-depth.md
    resolution: modified
formal_docs:
  design: "none: the Scout still returns the existing envelope and docs queries consume unchanged metadata"
  domain: "none: the same activity owner and Scout keep their identities and workflow states"
  operations: "none: the same failure statuses and caller checks apply without new recovery commands"
---

# Reconciliation of `SPEC-direct-scout-discovery`

## Contracts and decisions

- `CAP-DLV-delivery-roles#direct-document-discovery` and `CAP-DLV-delivery-roles#early-scout-evidence`
  govern the direct assignment and evidence limits in the Scout role, both workers and `spec-delegate`.
  The brief selects commit or working tree evidence, including any relevant local edits. The Scout
  and caller check that same snapshot. The early request has no write exception. Separate materials and required review duties stay intact.
- `CAP-HARN-agent-guidance#decisions-before-choices` and `CAP-HARN-agent-guidance#purpose-and-decisions-in-a-brief`
  distinguish an open evidence request from a substantive brief. The caller checks decisive originals
  and consumer exceptions before acting. `CAP-DLV-proposal-planning#moonshot-brief` remains restricted.
- `CAP-HARN-agent-guidance#supplementary-search` covers the shared decision guide, Scout, planning,
  specification overlap, impact and standalone Intent guidance. A verified positive lookup skips broad
  enumeration only. A missing owner or link can require paging through metadata, without keyword or
  embedding search. `CAP-DOCS-documentation-ownership#limits-of-a-negative-finding` still applies.
- `ADR-direct-scout-discovery` §4 replaces only the pre-brief requirement for evidence in
  `ADR-decision-context`, the intermediary option for discovery in `ADR-sdd-delegation-depth` and
  the word fallback in `ADR-decision-discovery`. Each reciprocal pointer resolves as partial.
  The two delivery Intent records distinguish discovery from general delegation.
- The workflow, use case outcomes and `ARCH-04-delivery-strategy` §5 nesting rules remain unchanged.
  No planned rule in these targets was delivered. No source feedback or work was deferred.

## Verification

At 8400f834 the Scout source resolved only to `CAP-HARN-agent-guidance`. At cb7d704d the same
`docs list --file` returned that owner and `CAP-DLV-delivery-roles`. The latter's choice metadata
links to `global/intent/direct-scout-discovery` and its Basis. The direct discovery rule has a
one-hop citation to the same ADR. No timing, token or agent comparison is inferred.

The integration fixture follows checkout to the decision, retains the dispatch fee exception
after partial replacement and checks area-free and missing records. The affected unit and integration
tests and selected E2E passed on cb7d704d, along with lint, types, sync and CI rules.
