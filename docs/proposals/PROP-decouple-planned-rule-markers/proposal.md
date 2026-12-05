---
id: PROP-decouple-planned-rule-markers
title: Decouple planned rule markers from work IDs and simplify proposal conflict handling
summary: "Keep bare [planned] and [partial] capability rule markers while removing PROP/SPEC work-ID coupling, temporary-name and handoff rewrites, planned-rule checks, and derived worker scope, adding a planned-with-tests notice, and simplifying conflict settling."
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

# [PROP-decouple-planned-rule-markers] Decouple planned rule markers from work IDs and simplify proposal conflict handling

## 1. Background & Hypothesis

Embedding `PROP`/`SPEC` work IDs into inline `[planned: PROP-...]` / `[planned: SPEC-...]` markers and
`Replaces **<old>**.` temporary-name rewrites inside shared `docs/capabilities/` files drove a large share of
`MS-capability-contract-status` process and tooling weight:

- A 1,482-LOC merge conflict settler (`devkit spec proposal settle-conflicts`), `spec-planned-rules` work-ID hygiene
  checks (`SPEC_PLANNED_WITHOUT_WORK`, `SPEC_PLANNED_WORK_ENDED`), `PROP-`→`SPEC-` planned-rule handoff rewrites, and a
  `planned-rules` derived Planning worker scope exist solely to bind inline `[planned]` markers to active work IDs
  across Planning and handoff.
- A 9-step unmerged rejection procedure (`ADR-discard-rejected-planning`) was introduced to keep shared-capability edits
  from rejected Planning branches off the base branch.
- Under the Doc-first Living Spec model, bare `[planned]` and `[partial]` inline rule markers remain valuable for
  authoring design direction and tracking single-document `active` / `partial` / `planned` progress without requiring an
  existing `PROP` or `SPEC` ID, while dynamic active-work visibility is supplied on demand by
  `PROP-active-work-cli-overlay`.

**Hypothesis**: Keeping bare `[planned]` and `[partial]` inline rule markers while removing `[planned: <PROP|SPEC ID>]`
work-ID syntax, `Replaces **<old>**.` rewrites, `spec-planned-rules` hygiene notices, `PROP-`→`SPEC-` handoff rewrites,
and the `planned-rules` derived worker scope—adding a low-cost non-blocking drift notice when a `[planned]` rule already
has linked contract tests, and retiring or narrowing `settle-conflicts` and `ADR-discard-rejected-planning`—preserves
Doc-first authoring while restoring parallel Proposal Planning on shared areas and cutting workflow complexity.

## 2. Technical Spike Questions

- **Q1 (Bare `[planned]` / `[partial]` contract & drift notice)**: What exact syntax and semantics apply to bare
  `[planned]` and `[partial]` markers in `CAP-DOCS-document-model` and `CAP-DOCS-contract-evidence` (amending
  `ADR-planned-direction-placement` and `ADR-rule-markers`), and what non-blocking notice code and output shape should
  `devkit docs show` / `devkit docs evidence` emit when a `[planned]` rule already has linked contract tests (`linked`)?
- **Q2 (`settle-conflicts` disposition)**: Once Proposal Planning no longer mutates shared capability files to embed
  work IDs, should `devkit spec proposal settle-conflicts` (`CAP-DLV-proposal-handoff`) retire completely or narrow to
  sibling-proposal ID rewrites only?
- **Q3 (Rejection workflow disposition)**: Should `ADR-discard-rejected-planning` remain as a simpler unmerged discard
  policy or return to ordinary rejection cleanup once rejected Planning branches never touch shared `docs/capabilities/`?

## 3. Proposed Design & Impact

- **Keep bare `[planned]` and `[partial]`, remove work-ID syntax**: Retain bare `[planned]` and `[partial]` inline rule
  markers in `docs/capabilities/` so Doc-first authoring and single-document `active` / `partial` / `planned` progress
  tracking work without requiring an existing `PROP`/`SPEC` ID. Remove `[planned: <PROP|SPEC ID>]` work-ID parsing and
  binding plus `Replaces **<old>**.` temporary-name rewrite rules from `CAP-DOCS-document-model`,
  `CAP-DOCS-contract-evidence`, `packages/devkit-docs/src/devkit_docs/features/documents/`, `features/evidence/`, and
  `docs` bundle guidance (superseding/amending `ADR-planned-direction-placement` and `ADR-rule-markers`).
- **Low-cost non-blocking drift notice**: Emit a non-blocking advisory notice in `devkit docs show` and
  `devkit docs evidence` when a `[planned]` rule already has linked contract tests (`linked`), nudging authors to clear
  stale `[planned]` markers without blocking delivery.
- **Remove planned-rule work-ID governance, handoff, and worker machinery**: Remove `spec-planned-rules` work-ID hygiene
  notices (`SPEC_PLANNED_WITHOUT_WORK`, `SPEC_PLANNED_WORK_ENDED` in `CAP-GOV-spec-rules`), `PROP-`→`SPEC-` planned-rule
  handoff rewrites (`CAP-DLV-proposal-planning`, `CAP-DLV-proposal-handoff`), and the `planned-rules` derived Planning
  worker scope (`CAP-DLV-delivery-roles`, `packages/devkit-spec/src/devkit_spec/features/worker/` and `spec-delegate`
  worker references).
- **Simplify conflict settling and rejection**: Retire or narrow `devkit spec proposal settle-conflicts` (Q2) and revisit
  the 9-step unmerged rejection surgery in `ADR-discard-rejected-planning` (Q3) via superseding ADRs under
  `docs/decisions/2026-12/`.
- **Guidance reconciliation**: Update `docs` bundle (`capability-writing`, `living-spec-writing`), `spec` bundle
  (`spec-plan`, `spec-specify`, `spec-sync`, `spec-review`, `spec-delegate`), and `drift-reconciliation`
  (`CAP-DLV-drift-reconciliation`, `packages/devkit-catalog/src/devkit_catalog/maintenance/`).

### Non-Goals

- **Scope Excluded**: Implementing the dynamic active-work CLI overlay (prerequisite `PROP-active-work-cli-overlay`) or
  changing Living Spec frontmatter status enums (`PROP-living-spec-status-unification`).
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or rewriting historical `specs/`.
- **Scope Excluded**: Modifying `MS-capability-contract-status` (archived milestone).

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `devkit spec proposal padr decouple-planned-rule-markers "<title>" --summary "<Y-statement>"`
  records a PADR in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept decouple-planned-rule-markers --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged; an eligible draft may instead be
  accepted with `--direct` on the base. Development starts with
  `devkit spec proposal handoff decouple-planned-rule-markers`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-decouple-planned-rule-markers --discard` deletes the Planning branch unmerged.
