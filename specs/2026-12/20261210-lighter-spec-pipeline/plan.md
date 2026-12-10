---
id: PLAN-lighter-spec-pipeline
spec: SPEC-lighter-spec-pipeline
---

# Technical Plan: `SPEC-lighter-spec-pipeline` Relax spec pipeline constraints

## 1. Architecture Overview & Impact

- Target Area: the delivery Living Spec and the spec bundle guidance in `packages/devkit-spec/`; one code change in
  the `governance` feature of `devkit-spec`.
- Target Docs Blueprint: `PROP-lighter-spec-pipeline-target` (Living Spec targets for this plan and reconcile.md).
- Decisions: `ADR-record-commits-per-actor-turn`, `ADR-moonshot-by-judgment` and
  `ADR-read-only-playbook-offer-non-blocking`, already accepted at handoff with their reciprocal pointers.
- No new package, feature, layer, feature edge or test tier. The rule fix stays in
  `devkit_spec.features.governance.usecases.reconcile_contract`, using `devkit_core.core.paths.normalize_relpath`
  it already imports.

Two waves. Wave 1 changes the Living Spec so the guidance in wave 2 has a contract to follow; it also repairs the
`@pytest.mark.contract` IDs of the three renamed rules in the same wave, so `devkit rules check` stays clean at the
wave boundary. Wave 2 runs the guidance and the rule fix as parallel leaves with disjoint files.

Renamed rules (new names from `target-docs.md`, so the IDs change and every citation is repaired; the table names them as plain text because the old IDs
stop resolving when the new ones start; completed specs
keep their history):

| Old ID | New ID |
| --- | --- |
| CAP-DLV-delivery-workflows#stage-commits-and-record-only-opt-in | CAP-DLV-delivery-workflows#record-commits-per-actor-turn |
| CAP-DLV-proposal-planning#moonshot-in-planning | CAP-DLV-proposal-planning#moonshot-by-judgment |
| CAP-DLV-proposal-planning#moonshot-record | CAP-DLV-proposal-planning#moonshot-material |
| CAP-HARN-agent-guidance#playbooks-offered-at-intake-run-on-confirmation | CAP-HARN-agent-guidance#playbooks-offered-at-intake-writing-ones-wait |

## 2. Component Breakdown & Interface Contracts

### Planned Boundaries:
- `docs/capabilities/delivery/CAP-DLV-delivery-workflows.md`
- `docs/capabilities/delivery/CAP-DLV-proposal-planning.md`
- `docs/capabilities/delivery/CAP-DLV-project-policy.md`
- `docs/capabilities/delivery/CAP-DLV-delivery-roles.md`
- `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
- `docs/capabilities/governance/CAP-GOV-spec-rules.md`
- `docs/usecases/delivery/UC-drive-development-to-integration.md`
- `docs/decisions/` (reference and wording repairs only)
- `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/` (guidance named in `target-docs.md` section 4 and the
  `reconcile_contract` rule folder)
- `packages/devkit-spec/src/devkit_spec/features/governance/usecases/reconcile_contract.py`
- `packages/devkit-spec/tests/integration/`
- Sync outputs under `.devkit/managed/` and the projected agent files, produced by `devkit sync` only.

### Excluded Boundaries:
- `packages/devkit-adaptive/`
- `docs/architecture/` (`ARCH-04-2-delivery-policy` is unchanged)

### Interface: `RULE-reconcile-contract` fix

`ReconcileContract.fix()` rewrites each `targets[].file` that is safe but not canonical to
`normalize_relpath(file)` in the frontmatter of `reconcile.md`, leaving the rest of the file byte-identical. It skips
an entry whose normalized path another entry already lists (the duplicate error stays). The canonical-form violation
is reported as fixable; severity and every other check are unchanged.

## 3. Verification & Test Plan

- Guidance tests in `packages/devkit-spec/tests/integration/bundles/spec/` pin each changed sentence and the absence
  of the removed ones (stage-boundary commits, the moonshot counter line, the `XL` split trigger, the "Feedback
  recorded" echo).
- Rule tests in the `reconcile_contract` rule folder and
  `packages/devkit-spec/tests/integration/features/governance/test_reconcile_contract_base.py` cover the fix, the
  duplicate skip and an unchanged second check (AC-11).
- `uv run devkit docs show` for each new rule ID (AC-01, AC-06, AC-08); `git diff` of `ARCH-04-2-delivery-policy`
  and Rules 9 and 12 empty (AC-12).
- Complete set: `just lint-check`, `just check`, `just test-affected --base f1ccad2e9`, `uv run devkit rules check`,
  `uv run devkit sync --check`.
- Outcome (B): the baseline is the evidence material at `628ddad78`; the Host reruns its `compact.py` after landing,
  since the per-Unit commit count is measurable only on Units written after this change.
