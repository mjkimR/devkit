---
reconcile_id: REC-project-steering-reading
status: resolved
targets:
  - file: docs/system/architecture/ARCH-04-delivery-strategy.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-drive-development-to-integration.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/direction/intents/delivery/adaptive-delegation.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261224-adaptive-host-discretion.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-decision-context.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-project-steering-reading.md
    resolution: modified
formal_docs:
  design: "none: The bundle reads topics directly. No change to choice identity, provider logic or persisted state."
  domain: "none: The existing glossary distinguishes a governing value and Intent. The guidance adds no entity or lifecycle."
  operations: "none: File access gaps stay with the authorized reader. No service or recovery routing changes."
---

# Reconciliation of `SPEC-project-steering-reading`

## Scope and comparison

Compared the shipped development and docs bundles at 9112e9c7d with the blueprint and the handoff
from main at 8a39f39d9. The handoff already added the two partial supersession pointers.
Checked their text against `ADR-project-steering-reading` §4 and retained the separate
`ADR-direct-scout-discovery` exception. Replaced the eight draft traces with delivered rule IDs,
including the original IDs for Host discretion and Adaptive recommendations.

- AC-01. `CAP-DOCS-document-model` owns project topics and scoped values. `CAP-DOCS-docs-bundle`
  describes background summaries. The source writing instruction and guidance tests distinguish both.
  `DESIGN-choice-identity` remains accurate because the four source locations, original links and
  diagnostics in the choice fixtures are unchanged. The provider fixture checks root and package context.
- AC-02. `ARCH-04-delivery-strategy` links existing activities to `CAP-HARN-agent-guidance`.
  `UC-plan-and-hand-off-a-proposal` and `UC-drive-development-to-integration` follow the synchronized
  Planning and specification routes through SDD context. No new step for settled implementation.
- AC-03. `CAP-DLV-adaptive-development`, `global/intent/adaptive-delegation` and
  `UC-advance-an-idea` reflect Adaptive step 3, delegation limits and the retained governing-document
  rule. The owner chose the reading exception for future tasks. No new gate or authority follows.
- AC-04. `CAP-HARN-agent-guidance` owns scope, reuse, refresh and access gaps in the shared reading
  instructions. The fixture walkthrough in `PLAN-project-steering-reading` §7 covers missing inputs,
  changed bodies and continued protection under `CAP-DOCS-documentation-ownership#protected-changes`.

No planned rule or document in these targets was activated. Existing marker examples describe syntax.
There is no model change, source feedback or deferred implementation. Intent selectors and links
between purposes remain separate in `PROP-intent-applicability-and-purpose`.

The entrypoint derivation proposed broad bundle directories and test files. Existing entrypoints and
the focused rule links already identify the reading context. No additional directory or test is a
document entrypoint. The shared reference inventory in `CAP-HARN-agent-guidance` §4.1 includes the
synchronized project reading file alongside the other two shared references.
