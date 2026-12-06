---
id: PROP-decouple-planned-rule-markers
title: Decouple planned rule markers from work IDs and simplify proposal conflict handling
summary: "Keep bare [planned], [partial], and work-ID-free Replaces **<old>**. markers while retiring work-ID coupling and handoff rewrites, permitting Doc-first planned authoring at sdd-session depth, adding multi-signal non-blocking drift/staleness notices, and simplifying conflict settling."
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
    - docs/decisions/
    - docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    - docs/usecases/governance/UC-keep-the-living-spec-consistent.md
    - docs/development/reference/rules.md
    - docs/steering/glossary.md
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/src/devkit_docs/features/governance/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/src/devkit_spec/base/
    - packages/devkit-spec/src/devkit_spec/features/entrypoints/
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - packages/devkit-spec/src/devkit_spec/features/delivery/
    - packages/devkit-spec/src/devkit_spec/features/governance/
    - packages/devkit-spec/src/devkit_spec/features/worker/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/
    - packages/devkit-spec/pyproject.toml
    - packages/devkit-spec/README.md
    - packages/devkit-spec/tests/
    - packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/
    - packages/devkit/tests/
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

Embedding `PROP`/`SPEC` work IDs into inline `[planned: <PROP|SPEC ID>]` markers inside shared `docs/capabilities/`
files drove a large share of `MS-capability-contract-status` process and tooling weight:

- A 1,482-LOC merge conflict settler (`devkit spec proposal settle-conflicts`), `spec-planned-rules` work-ID hygiene
  checks (`SPEC_PLANNED_WITHOUT_WORK`, `SPEC_PLANNED_WORK_ENDED`), `PROP-`→`SPEC-` planned-rule handoff rewrites, and a
  `planned-rules` derived Planning worker scope exist solely to bind inline `[planned]` markers to active work IDs
  across Planning and handoff.
- A 9-step unmerged rejection procedure (`ADR-discard-rejected-planning`) was introduced to keep shared-capability edits
  from rejected Planning branches off the base branch.
- Under the Doc-first Living Spec model, bare `[planned]`, `[partial]`, and work-ID-free `Replaces **<old>**.`
  (`**New name**: [planned] Replaces **Old name**.`) inline markers remain essential for authoring planned replacements
  and tracking single-document `active` / `partial` / `planned` progress without overwriting active capability rules,
  creating conflicting `MUST` statements, or requiring an existing `PROP`/`SPEC` ID—while dynamic active-work
  visibility is supplied on demand by `PROP-active-work-cli-overlay`.
- At the same time, SDD needs an explicit `sdd-session` Doc-first authoring lane for creating `status: planned` documents
  or `[planned]` rules without touching production code or active behavioral contracts, paired with multi-signal
  non-blocking drift and anti-rot checks (because `@pytest.mark.contract` is opt-in) and `[planned]`-aware `RULE-cli-contract`
  and `reconcile` inspection.

**Hypothesis**: Keeping bare `[planned]`, `[partial]`, and work-ID-free `Replaces **<old>**.` markers while retiring
`[planned: <PROP|SPEC ID>]` work-ID syntax (`Rule.work`, `Reference.marker`), `PROP-`→`SPEC-` handoff rewrites,
`SPEC_PLANNED_WITHOUT_WORK` / `SPEC_PLANNED_WORK_ENDED` notices, and the `planned-rules` derived worker scope—while
permitting pure Doc-first authoring at `sdd-session` depth, adding multi-signal non-blocking drift/staleness notices
and planned-inventory hygiene, and retiring or narrowing `settle-conflicts` and `ADR-discard-rejected-planning`—preserves
Doc-first authoring while restoring parallel Proposal Planning on shared areas and cutting workflow complexity.

## 2. Technical Spike Questions

- **Q1 (Bare `[planned]` / `[partial]`, `Replaces **<old>**.`, `## 4` & multi-signal drift/hygiene)**: What exact
  syntax and semantics apply to bare `[planned]`, `[partial]`, work-ID-free `Replaces **<old>**.`
  (`**New name**: [planned] Replaces **Old name**.`), and planned `## 4` interface entries (`(planned)` or tied to a
  `[planned]` rule) in `CAP-DOCS-document-model` and `CAP-DOCS-contract-evidence` (amending
  `ADR-planned-direction-placement`, `ADR-rule-markers`, `ADR-computed-rule-status` clause 4 `work`, and
  `ADR-rule-show` clauses 3, 8, and 9 `work`/`work_status`)? What non-blocking notice codes and output shapes should
  `devkit docs show` / `devkit docs evidence` emit when a `[planned]` rule already has linked contract tests
  (`linked`) or a `status: planned` document has live `entrypoints:`, and how should `hygiene` replace
  `SPEC_PLANNED_WITHOUT_WORK` / `SPEC_PLANNED_WORK_ENDED` with a planned-inventory / staleness summary while settling
  `SPEC_PARTIAL_MALFORMED`?
- **Q2 (`settle-conflicts` disposition)**: Once Proposal Planning no longer mutates shared capability files to embed
  work IDs, should `devkit spec proposal settle-conflicts` (`CAP-DLV-proposal-handoff`) retire completely or narrow to
  sibling-proposal ID rewrites only?
- **Q3 (Rejection workflow disposition)**: Should `ADR-discard-rejected-planning` remain as a simpler unmerged discard
  policy or return to ordinary rejection cleanup once rejected Planning branches never touch shared `docs/capabilities/`?

## 3. Proposed Design & Impact

- **Keep bare `[planned]`, `[partial]`, and work-ID-free `Replaces **<old>**.`; remove work-ID syntax**: Retain bare
  `[planned]`, `[partial]`, and work-ID-free `Replaces **<old>**.` (`**New name**: [planned] Replaces **Old name**.`)
  in `docs/capabilities/` so Doc-first authoring and planned replacements do not overwrite active behavior or create
  conflicting `MUST` statements. Allow planned `## 4` interface entries in an `active` `CAP` when marked `(planned)`
  or tied to a `[planned]` rule, and exempt `[planned]` rule line extents in `RULE-cli-contract` (`devkit_agt` markdown
  scan only, zero `devkit_docs` import; update `docs/development/reference/rules.md`). Retire `[planned: <PROP|SPEC ID>]`
  work-ID syntax, `Rule.work`, and `Reference.marker` (`document_reference.py`) across `CAP-DOCS-document-model`,
  `CAP-DOCS-contract-evidence`, `packages/devkit-docs/src/devkit_docs/features/documents/`, `features/evidence/`,
  `features/governance/`, and `docs` bundle guidance (updating `ADR-planned-direction-placement`, `ADR-rule-markers`,
  `ADR-computed-rule-status` clause 4 `work` field, and `ADR-rule-show` clauses 3, 8, and 9 `work`/`work_status` fields).
- **Explicit Doc-first authoring lane in SDD**: Amend `CAP-DLV-delivery-workflows` and `spec` bundle (`AGENTS.md.jinja`,
  `sdd-session-feature.md`, `spec` skill `SKILL.md.jinja`) so pure Doc-first design authoring—creating `status: planned`
  Living Spec documents or adding/editing `[planned]` capability rules without modifying production code or active
  behavioral contracts—is permitted at **`sdd-session` depth** (while active contract or code behavior changes still
  require `spec` depth, or `sdd-proposal` when direction is unsettled). State explicitly that agents never implement
  `[planned]` rules or `status: planned` documents unless the current task or acceptance criteria scope them in.
- **Multi-signal non-blocking drift & anti-rot checks**: Because `@pytest.mark.contract` is opt-in, pair the
  non-blocking `[planned]` + `linked` notice in `devkit docs show` / `devkit docs evidence` with:
  1. A non-blocking staleness notice when a `status: planned` document has live `entrypoints:` (`spec-entrypoints`,
     `features/evidence/`, and `hygiene`).
  2. Updating `spec-sync` and `reconcile-reviewer` to inspect all `[planned]` rules (including `Replaces **<old>**.`
     transitions) and `status: planned` frontmatter in every `reconcile.md` target document (replacing
     `devkit docs refs <SPEC ID> --direction in`).
  3. Replacing `SPEC_PLANNED_WITHOUT_WORK` / `SPEC_PLANNED_WORK_ENDED` in `hygiene` (`CAP-GOV-spec-rules`,
     `packages/devkit-spec/pyproject.toml`, settling `SPEC_PARTIAL_MALFORMED` in Q1) with a non-blocking
     planned-inventory / staleness summary.
  4. Updating `drift-reconciliation` (`CAP-DLV-drift-reconciliation`,
     `packages/devkit-catalog/src/devkit_catalog/maintenance/`) to check `[planned]` rules and `status: planned` docs
     against code, entrypoints, and Git age rather than skipping them.
- **Remove planned-rule handoff and worker machinery**: Remove `PROP-`→`SPEC-` planned-rule handoff rewrites
  (`CAP-DLV-proposal-planning`, `CAP-DLV-proposal-handoff`) and the `planned-rules` derived Planning worker scope
  (`CAP-DLV-delivery-roles`, `packages/devkit-spec/src/devkit_spec/features/worker/`, and `spec-delegate` worker
  references).
- **Simplify conflict settling and rejection**: Retire or narrow `devkit spec proposal settle-conflicts` (Q2) and
  revisit the 9-step unmerged rejection surgery in `ADR-discard-rejected-planning` (Q3) via superseding ADRs under
  `docs/decisions/`.
- **Guidance, usecase, glossary, and README reconciliation**: Update `docs` bundle (`capability-writing`,
  `living-spec-writing`), `spec` bundle (`spec-plan`, `spec-specify`, `spec-sync`, `spec-review`, `spec-delegate`,
  `reconcile-reviewer`), `UC-plan-and-hand-off-a-proposal`, `UC-keep-the-living-spec-consistent`,
  `packages/devkit-spec/README.md` (`settle-conflicts` CLI citation), and `docs/steering/glossary.md`.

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
