---
id: PROP-retire-planned-rule-markers
title: Retire inline planned rule markers and simplify proposal conflict handling
summary: "Retire inline planned rule markers and temporary-name rewrites in shared capabilities, settle the partial marker fate, remove planned-rule checks and derived worker scope, and retire or narrow settle-conflicts and unmerged rejection cleanup."
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/delivery/
priority: high                        # critical | high | medium | low
size: L                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
depends_on: [PROP-active-work-cli-overlay]
boundaries:
  owns:
    - docs/capabilities/
    - docs/decisions/2026-12/
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/src/devkit_spec/base/
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - packages/devkit-spec/src/devkit_spec/features/delivery/
    - packages/devkit-spec/src/devkit_spec/features/governance/
    - packages/devkit-spec/src/devkit_spec/features/worker/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/
    - packages/devkit-spec/tests/
    - packages/devkit-catalog/src/devkit_catalog/maintenance/
    - packages/devkit-catalog/tests/
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-retire-planned-rule-markers] Retire inline planned rule markers and simplify proposal conflict handling

## 1. Background & Hypothesis

Inline `[planned: PROP-...]` / `[planned: SPEC-...]` markers and `Replaces **<old>**.` temporary-name rewrites inside
shared `docs/capabilities/` files drove a large share of `MS-capability-contract-status` process and tooling weight:

- A 1,482-LOC merge conflict settler (`devkit spec proposal settle-conflicts`), `spec-planned-rules` hygiene checks
  (`SPEC_PLANNED_WITHOUT_WORK`), planned-rule handoff rewrites, and a `planned-rules` derived worker scope exist solely
  to manage shared-capability edits across Planning and handoff.
- A 9-step unmerged rejection procedure (`ADR-discard-rejected-planning`) was introduced to keep shared-capability edits
  from rejected Planning branches off the base branch.
- With dynamic active-work visibility established by `PROP-active-work-cli-overlay`, planned changes no longer need
  inline markers inside shared capability contracts.

**Hypothesis**: Retiring inline `[planned: <ID>]` markers and `Replaces **<old>**.` rewrites, settling the fate of
`[partial]` markers, removing `spec-planned-rules` / handoff rewrites / `planned-rules` derived worker scope, and
retiring or narrowing `settle-conflicts` and `ADR-discard-rejected-planning` restores parallel Proposal Planning on
shared areas and removes substantial workflow complexity.

## 2. Technical Spike Questions

- **Q1 (`[partial]` marker fate)**: Should the `[partial]` inline rule marker stay as a lightweight marker for current
  behavior within a stated limit, or retire to ordinary prose so `CAP-DOCS-document-model` carries no inline rule
  status markers at all?
- **Q2 (`settle-conflicts` disposition)**: Once Proposal Planning stops editing shared capability files, should
  `devkit spec proposal settle-conflicts` (`CAP-DLV-proposal-handoff`) retire completely or narrow to sibling-proposal
  ID rewrites only?
- **Q3 (Rejection workflow disposition)**: Should `ADR-discard-rejected-planning` remain as a simpler unmerged discard
  policy or return to ordinary rejection cleanup once rejected Planning branches never touch shared `docs/capabilities/`?

## 3. Proposed Design & Impact

- **Retire inline `[planned: <ID>]` markers**: Remove `[planned: PROP/SPEC]` parsing, status tokens, and
  `Replaces **<old>**.` temporary-name rewrite rules from `CAP-DOCS-document-model`, `CAP-DOCS-contract-evidence`,
  `packages/devkit-docs/src/devkit_docs/features/documents/`, `features/evidence/`, and `docs` bundle guidance
  (superseding `ADR-planned-direction-placement` and the planned-marker portion of `ADR-rule-markers`). Settle and
  apply the `[partial]` marker decision (Q1).
- **Remove planned-rule governance, handoff, and worker machinery**: Remove `spec-planned-rules`
  (`SPEC_PLANNED_WITHOUT_WORK` in `CAP-GOV-spec-rules`), planned-rule handoff rewrites (`CAP-DLV-proposal-planning`,
  `CAP-DLV-proposal-handoff`), and the `planned-rules` derived worker scope (`CAP-DLV-delivery-roles`,
  `packages/devkit-spec/src/devkit_spec/features/worker/` and `spec-delegate` worker references).
- **Simplify conflict settling and rejection**: Retire or narrow `devkit spec proposal settle-conflicts` (Q2) and revise
  `ADR-discard-rejected-planning` (Q3) via superseding ADRs under `docs/decisions/2026-12/`.
- **Guidance reconciliation**: Update `docs` bundle (`capability-writing`, `living-spec-writing`), `spec` bundle
  (`spec-plan`, `spec-specify`, `spec-sync`, `spec-review`, `spec-delegate`), and `drift-reconciliation`
  (`CAP-DLV-drift-reconciliation`, `packages/devkit-catalog/src/devkit_catalog/maintenance/`).

### Non-Goals

- **Scope Excluded**: Implementing the dynamic active-work CLI overlay (prerequisite `PROP-active-work-cli-overlay`) or
  changing Living Spec frontmatter status enums (`PROP-living-spec-status-unification`).
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or rewriting historical `specs/`.
- **Scope Excluded**: Modifying `docs/roadmap/MS-capability-contract-status.md`.

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `devkit spec proposal padr retire-planned-rule-markers "<title>" --summary "<Y-statement>"`
  records a PADR in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept retire-planned-rule-markers --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged; an eligible draft may instead be
  accepted with `--direct` on the base. Development starts with
  `devkit spec proposal handoff retire-planned-rule-markers`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-retire-planned-rule-markers --discard` deletes the Planning branch unmerged.
