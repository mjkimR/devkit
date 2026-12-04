---
reconcile_id: REC-review-verified-rules
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-deep-research.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-design-exploration.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-idea-discovery.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-performance-pass.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-release-handbook.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-review-refactor.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-sdd-baseline-adoption.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-test-management.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-documentation-ownership.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-command-design.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
formal_docs:
  design: "none: the DESIGN documents cover the delivery and distribution areas; none owns the marker parser, the evidence status service or the planned-rule hygiene extension, whose contracts are capabilities (CAP-DOCS-document-model 3.6, CAP-DOCS-contract-evidence 3.4)"
  domain: "none: the DOMAIN documents cover delivery and distribution lifecycles; a rule marker keyword and a computed status value add no domain entity, state or lifecycle"
  operations: "none: no operations document routes devkit docs evidence, devkit docs show or hygiene notices; the five cover assignment attention, distribution sync, host hooks, MCP refusals and search routing"
---

# Reconcile: `SPEC-review-verified-rules`

## Planned rules retired

- `CAP-DOCS-document-model` section 3.6: rule 11 **Review marker** folded into **Rule markers** (three keywords, the
  `review` meaning and its criterion), **Marker lookalikes** (an argument on `partial` or `review`) and **Marker
  record** (`marker` gains `review`), then deleted; section 2 In-Scope and the `summary` name the `review` marker. The
  rule IDs `rule-markers`, `marker-lookalikes` and `marker-record` stay.
- `CAP-DOCS-contract-evidence` section 3.4: **Computed status** deleted and **Computed status with review** renamed to
  it at position 1 (rule ID `computed-status` stays); **Tested review marker**, **Review in reports** and **Status
  selection** renumbered to 2-4; **Status is data** moves to 5 and **No stored status** to 6. Only "3.4 rule 1" was
  cited by number elsewhere, and it still names **Computed status**. `summary`, sections 1, 2, 4.2-4.7 and the
  section 5 example carry `review`, `--status` and `RULE_REVIEW_TESTED` (new 4.7 row; `ARGUMENT_INVALID` row names an
  unknown `--status`); 3.5 rule 3 needed no change.
- `CAP-GOV-spec-rules` section 3.18: `SPEC_REVIEW_MALFORMED` joins the list of rule 2, rule 5 deleted, the lead names
  planned, partial and review markers.
- `CAP-DLV-delivery-workflows` section 3: the two `devkit docs evidence` sentences of rule 15 replaced with rule 18's
  text, rule 18 deleted.

## Other targets

- `CAP-DLV-drift-reconciliation` section 3 rule 3 (an unnamed numbered item, no rule ID): a `[review]`-marked rule is
  no coverage gap, matching the `drift-reconciliation` playbook edit (review-01 finding 1); test-less `[planned]` and
  `[partial]` rules stay coverage gaps as before.
- `docs/steering/glossary.md` **Rule status**: the status values gain `review` (Tier B extension on Task 1.2, the entry
  restates `CAP-DOCS-contract-evidence` section 3.4 rule 1).
- The 13 backfilled capabilities gain only `[review]` markers on 136 rules; the per-rule judgment is
  `materials/backfill-judgment.md`. No rule text other than the marker changed.

## Delivered rules without a test

`uv run devkit docs evidence <rule ID>... --uncovered` over the rules that absorbed a removed planned marker
(`CAP-DOCS-contract-evidence#computed-status`, `#tested-review-marker`, `#review-in-reports`, `#status-selection`,
`CAP-DOCS-document-model#rule-markers`, `#marker-lookalikes`, `#marker-record`, `CAP-GOV-spec-rules#planned-rule-notices`,
`CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`) lists none: all nine are `implemented`.

## Backfill verification

At the backfill head, `devkit docs evidence --status unverified -n 0 --format json` lists exactly the 13
`test-missing` rules of the table (no `CAP-VIEW-repository-viewer` rule is still `unverified`) and `--status review`
exactly the 136 `review` rules; neither raises `RULE_REVIEW_TESTED`.

## Guidance alignment

`reconcile-check-01` raised two P3 wording findings, fixed in 02d0bb7a2: the `drift-reconciliation` playbook names
test-less `[planned: <ID>]` and `[partial]` rules as coverage gaps (as `CAP-DLV-drift-reconciliation` rule 3 does), and
`capability-writing` states the marker criterion in the words of `CAP-DOCS-document-model` section 3.6 rule 8 ("the
structure of an index or shipped file"; an agent-written report is not a shipped file).

## Entrypoints

`devkit spec entrypoints derive` offered only the cross-join of the task boundaries with the targets; no pair was
applied. The doorways the change touched are already declared: `features/evidence/` (`CAP-DOCS-contract-evidence`),
`features/documents/` (`CAP-DOCS-document-model`), `features/governance/usecases/hygiene.py` (`CAP-GOV-spec-rules`) and
the `drift-reconciliation` playbook (`CAP-DLV-drift-reconciliation`); the backfilled capabilities only gained markers.

## Not changed

- `docs/decisions/`: the handoff promoted `ADR-review-rule-status` and wrote the reciprocal pointers.
- Use cases: none restates the rule statuses or the reconcile evidence check; `UC-keep-the-living-spec-consistent`
  routes reconcile through `spec-sync`, whose guidance changed.
- `docs/development/reference/`, `guides/`: neither names the status values or the `--status` option.
