---
reconcile_id: REC-code-sweep-checklists
status: pending
targets: []
formal_docs:
  design: "none: The seven prompts reuse the existing finding fields and local report. No persisted layout or derivation changes."
  domain: "none: The CLI output label identifies an issue in the existing table. Command ratings and finding lifecycles stay intact."
  operations: "none: The router still ends with a local report. No recovery procedure or action owner changes."
---

# [REC-code-sweep-checklists] Checklist evidence and existing sweep guarantees

## Contract comparison

Compared `58dbc3b` through `7e4d79a` against `CAP-DLV-maintenance-sweep` and
`UC-run-a-maintenance-sweep` steps 3–5. Only seven references under the existing skill and their integration
test changed outside this unit. The prompts stay local to each selected area. No Living Spec edits or waivers.

- Performance keeps measurement and classification under `CAP-DLV-maintenance-sweep#area-checklists`.
  Internal projection requires identical effects. Public changes still require contract evidence.
- MCP keeps response costs separate from tool ratings. CLI places a verified output issue in the existing table
  with an `output` label. The High command remains counted. The Low removal funnel and explicit confirmation
  in `CAP-DLV-maintenance-sweep#cli-surface` still apply. The mixed case in `reverify-01.yaml` confirms
  `CAP-DLV-maintenance-sweep#one-decision-round` priority order.
- Binding traces, counterexamples and cost checks preserve `CAP-DLV-maintenance-sweep#native-test-checks`.
  Drift checks stay in the general section under `CAP-DLV-maintenance-sweep#docs-drift-without-spec`.
  Compression and splitting expose dependencies in the existing proposal for a finding.
  No check authorizes a test edit.
- The unchanged router retains evidence, decisions and report fields. The application boundary remains with
  the caller under `ADR-essential-delegation-package` and the surviving clauses of `ADR-maintenance-sweep`.
  The scenario table in `PLAN-code-sweep-checklists` records counterexamples and measured sizes.
  Integration checks cover the eight references, invocation and 12,288-byte limit.

## Ownership and structure

At `7e4d79a` the skill router and bundle manifest are unchanged. The local table label assigns no new command
rating, identity, lifecycle state or decision. No new persisted layout, sorting key or code needs a design owner.
The existing priority rule governs the order. No operational action, recovery step or deployment changed.
`CAP-DIST-essential-bundle`, `ARCH-05-1-containers` and `ARCH-05-2-components` retain the same preset,
entrypoint, ownership and dependencies. The caller still routes any follow-up under `ARCH-04-delivery-strategy`.
There is no delivered planned marker or deferred work.
