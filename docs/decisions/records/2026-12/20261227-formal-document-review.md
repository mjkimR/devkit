---
id: ADR-formal-document-review
title: "Review the impact on design, domain and operations documents"
summary: "For delivery, we record affected formal documents or reasons for no impact in existing records to expose missing assessments, accepting reviewer judgment about coverage."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-formal-document-delivery-integration
  - ADR-recorded-formal-docs-assessment
---

# [ADR-formal-document-review] Review the impact on design, domain and operations documents

## 1. Context & Problem Statement

Planning, review and reconciliation need to check all three formal document roles. A missing assessment can be
invisible in free text, but another registry could establish neither source agreement nor usefulness. A check
must accommodate the 260 existing records written without the assessment.

## 2. Decision Drivers

- Complete affected-document coverage for all three formal kinds.
- One shared identity, ownership and entrypoint policy.
- Existing delivery authority and records, including adaptive neutrality.
- Source-specific verification, useful detail and no forced unaffected-layer edits.

- A skipped formal-document assessment is visible to a check or an independent reviewer.
- Existing records stay valid without a migration, cutoff date or setting.
- No new blocking mechanism while no ordinary spec has run under the formal-document steps.
- The record keeps the "bounded unaffected reason" model and never requires an empty document.

## 3. Considered Options

### Consume formal documentation policy at delivery boundaries (ADR-formal-document-delivery-integration)

1. (selected) Extend existing delivery boundaries and consume core policy; explicit semantic review remains necessary.
2. Share a delivery-specific checklist across spec/adaptive; reduces repetition but couples private assets or
   imposes delivery process on neutral docs guidance.
3. Add a runtime impact manifest; mechanically checks presence but adds a second registry and cannot prove source
   agreement. All options retain mandatory first-class kinds.

### Recorded formal-docs assessment and reimplementability review (ADR-recorded-formal-docs-assessment)

- **Keep the body-only assessment**: no cost, but nothing shows when it is skipped.
- **Reviewer questions only**: visible at `medium` and `high`, but `low` and a skipped reviewer call leave no trace.
- **A new `formal_docs` field holding IDs or reasons per role**: visible, but its IDs would get no existence check,
  alias repair or incoming references.
- **Role coverage in the existing `related_*` fields plus a `formal_docs` reason field, checked by
  `RULE-reconcile-contract`, with reviewer classes**: a skip fails the commit gate at every effort, IDs reuse
  existing reference checks and the reviewer checks content; costs one frontmatter field for reasons.
- **A date cutoff for old records** instead of the newly-resolved condition: needs a constant or setting and still
  re-checks historical records on explicit runs.

## 4. Decision Outcome

### Delivery responsibilities

- Extending delivery boundaries is selected for ownership consistency and existing authority with complete
  downstream coverage. (ADR-formal-document-delivery-integration)
- Planning and review assess every formal responsibility for the actual change, recording affected IDs/actions
  and source evidence or a bounded unaffected reason. (ADR-formal-document-delivery-integration) →
  `CAP-DLV-proposal-planning` formal impact rules
- SDD reconciliation compares affected formal statements and identity/reference/detail/artifact maintenance with
  retained source through existing records. (ADR-formal-document-delivery-integration) →
  `CAP-DLV-delivery-workflows#living-spec-before-dev-integration` reflection and
  `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor` coverage
- Delivery entrypoint derivation consumes the docs core's applicable-kind and path policy, with role-appropriate
  source review. (ADR-formal-document-delivery-integration) → `CAP-TRACE-code-entrypoints` derivation and review
  rules
- Adaptive authoring uses the same core formal ownership and maintenance contract without implicit SDD Units,
  envelopes, gates or immutable iteration history. (ADR-formal-document-delivery-integration) →
  `CAP-DLV-adaptive-development` project documents rules
- Baseline adoption treats required formal-document or source-evidence gaps as retained coverage gaps.
  (ADR-formal-document-delivery-integration) → `CAP-DLV-sdd-baseline-adoption` retained coverage rules
- The core decision replaces ID-free standing. This decision does not duplicate its supersession or alter
  approval, execution permissions, recovery ownership or neutral document formats.
  (ADR-formal-document-delivery-integration)

### Reconciliation checks

- Use role coverage through `related_*` IDs or `formal_docs` reasons, with reviewer classes, required only when
  a commit newly resolves the record. (ADR-recorded-formal-docs-assessment)
- Each of the design, domain and operations roles of a `reconcile.md` is covered by a nonempty
  `related_designs`, `related_domains` or `related_operations` list, or by `formal_docs.<role>: "none:
  <reason>"` with at least 20 non-whitespace characters, never both. (ADR-recorded-formal-docs-assessment) →
  `CAP-GOV-spec-rules` §3.10
- A snapshot run reports an uncovered role on a `resolved` record that the diff changes and that no parent of
  the commit has `resolved` (the base, and in a staged run any `MERGE_HEAD`, `CHERRY_PICK_HEAD` or
  `REVERT_HEAD`); other runs check a present `formal_docs` for form only. (ADR-recorded-formal-docs-assessment)
  → `CAP-GOV-spec-rules` §3.10
- `reconcile-reviewer` reports, for what `diff_scope` adds or changes: recorded coverage the diff contradicts
  (P1); a new persisted format, identity derivation or ordering without a statement in its owner (P2); a new
  code without a documented trigger condition (P2); new capability text that restates mechanism (P3).
  (ADR-recorded-formal-docs-assessment) →
  `CAP-DLV-delivery-workflows#activity-effort-sets-the-review-never-the-floor`
- The detailed assessment stays in the reconcile body; the frontmatter indexes it.
  (ADR-recorded-formal-docs-assessment) → `CAP-DLV-delivery-workflows#living-spec-before-dev-integration`
- Using existing relation fields and comparing against merge parents avoids a second registry or migration.
  Authors and reviewers judge source agreement using existing severity classes.
  (ADR-recorded-formal-docs-assessment)

## 5. Consequences

Existing runtime joins and targets can be reused when per-kind tests prove their behavior. Semantic impact and
source agreement remain explicit author/reviewer obligations; string-presence or path checks alone do not establish
them. The delivered core interface is consumed through its public policy; changed source invalidates affected comparisons.

- Positive: every new spec records an assessment for all three roles, and the reviewer has named questions for
  reimplementability gaps.
- Negative: one more frontmatter field per spec, and P2 findings that need a fix or a waiver reason.
- Risk: `none:` reasons written by rote; the reviewer's contradiction class is the only defence.
- Follow-up: once the reference code table shape has landed and five ordinary specs have completed under these
  checkpoints, evaluate them before proposing a rule that every declared code has a documented condition.

## 6. Confirmation

Check `RULE-reconcile-contract` and its tests. Review the affected sources against the formal assessment and the
reviewer contract at medium and high effort. Recheck if the source changes.
