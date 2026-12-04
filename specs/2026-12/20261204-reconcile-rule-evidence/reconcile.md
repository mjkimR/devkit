---
reconcile_id: REC-reconcile-rule-evidence
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-drift-reconciliation.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
formal_docs:
  design: "none: no persisted format, identity derivation, ordering or mechanism changes; the change is bundle text and one guidance test"
  domain: "none: no domain term is introduced or renamed; planned, contract marker and coverage gap are existing terms"
  operations: "none: no operational route, alert or runbook changes; the check runs inside reconcile and never blocks it"
---

# Reconcile: `SPEC-reconcile-rule-evidence`

## Targets

- `CAP-DLV-delivery-workflows` rule 15 (`activity-effort` sets the review): adds the implementer's `spec-sync` run of
  `devkit docs evidence <capability ID>... --uncovered` over capabilities holding a rule whose planned marker the
  change removes, the `reconcile-reviewer` `P2` finding for a listed rule without a stated reason, and the skip on
  `EVIDENCE_PLUGIN_DISABLED`, `EVIDENCE_COLLECTION_UNAVAILABLE` and `EVIDENCE_COLLECTION_FAILED`. Matches the
  `spec-sync` nested item and the `reconcile-reviewer` step 2 item (AC-01, AC-02, AC-04).
- `CAP-DLV-drift-reconciliation` section 3: rule 2 adds the per-rule review with `devkit docs evidence`, citation by
  rule ID and planned rules read as accepted direction; rule 3 adds a rule with no collected `contract` test as a
  coverage gap, never a mismatch. Matches the playbook's new §2 paragraph (AC-03, AC-04).
- `CAP-HARN-agent-guidance` section 4.4: the `spec-sync` row's command list adds `docs evidence`, which the new
  `spec-sync` step runs (Tier B scope extension of Task 2.1).

## No-impact reasoning

- `CAP-DOCS-contract-evidence`: the command, `--uncovered` and the three codes are used as documented; nothing
  changes in the evidence capability.
- `CAP-DLV-delivery-roles`: the `reconcile-reviewer` row already defers its findings to `CAP-DLV-delivery-workflows`
  rule 15, which now holds the new finding.
- `CAP-DLV-workflow-envelopes`: `severity` stays a descriptive label; a `P2` finding is an ordinary
  `reconcile-check` finding.
- `RULE-reconcile-contract` and `CAP-GOV-spec-rules`: unchanged by the Planning decision on placement.
- `UC-reconcile-living-spec-drift`: steps 3 and 3a already require evidence per finding and coverage gaps with
  reasons; per-rule review refines the capability only.
- `UC-drive-development-to-integration`: step 4 already states that `reconcile-reviewer` verifies contract coverage;
  the finding list lives in the capability.
- `docs/architecture/`: no package, feature edge or layer changes; `.devkit/architecture.toml` is unchanged.

## Item-level evidence check

The diff removes no `[planned: <ID>]` marker (`devkit docs refs SPEC-reconcile-rule-evidence --direction in` lists
no capability), so no delivered rule needs collected evidence. Rule 15 of `CAP-DLV-delivery-workflows`, which this
change extends, gains the `contract` test
`test_a_delivered_planned_rule_without_collected_evidence_is_checked` in
`packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`.

## Scope extensions

`docs/capabilities/harness/CAP-HARN-agent-guidance.md` (Task 2.1): one cell of the `spec-sync` skill row, which
restates the commands of the step `CAP-DLV-delivery-workflows` rule 15 extends.

`packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py` (Task 1.1): its
four-class test counted every `P` item of the reviewer's step 2, so the new step 2 item failed it; the test now
reads the nested reimplementability items only and keeps its four-class assertion, and a new test checks the AC-01
and AC-02 text.

## Entrypoints

`devkit spec entrypoints derive` proposed the three bundle assets and the guidance test for both delivery
capabilities; none is applied. `CAP-DLV-drift-reconciliation` already declares the playbook. For
`CAP-DLV-delivery-workflows` the change adds one sentence to rule 15, and the skill and role files are reading
starts of `spec-sync` and the reviewer role, not of the workflow catalog; tests are never entrypoints.

## Deferred work and source feedback

None. The spec carries no source feedback, and no planned rule names this spec.
