---
id: PROP-living-spec-status-unification
title: Unify Living Spec frontmatter statuses and terminal handling
summary: "Unify frontmatter lifecycle statuses and terminal handling across all Living Spec kinds, enforce them in RULE-spec-format, and keep work-progress statuses restricted to work documents."
status: draft                         # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
boundaries:
  owns:
    - docs/capabilities/documents/CAP-DOCS-document-model.md
    - docs/capabilities/governance/CAP-GOV-spec-rules.md
    - docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
    - docs/decisions/
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/governance/
    - packages/devkit-docs/src/devkit_docs/bundles/docs/
    - packages/devkit-docs/tests/
    - packages/devkit-viewer/
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-living-spec-status-unification] Unify Living Spec frontmatter statuses and terminal handling

## 1. Background & Hypothesis

Under the current document model (`CAP-DOCS-document-model`), Living Spec frontmatter `status` values are inconsistent
and partially unvalidated:

- Capability frontmatter `status` is unvalidated by `RULE-spec-format`, and `deprecated` is absent from
  `Kind.terminal_statuses` in `kinds.py`, so retired capabilities remain active in evidence reports, active lint checks,
  and default `devkit docs list` output.
- Living Spec kinds (`CAP`, `UC`, `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`) do not share a single validated lifecycle
  status enum, and `ARCH` has an inconsistent `FormatScope` relative to other Living Spec kinds.
- Work-progress statuses (`planned`, `reviewing`, `accepted`, `in-progress`, `completed`, `done`, `dropped`) belong on
  work documents (`MS`, `PROP`, `SPEC`) rather than Living Spec contracts.

**Hypothesis**: Standardizing every Living Spec kind on one validated frontmatter `status` vocabulary, populating
`Kind.terminal_statuses` consistently so retired documents become historical across lookup/evidence/lint, and keeping
work-progress statuses strictly on work documents resolves lifecycle contradictions cleanly and aligns `devkit-viewer`
status display.

## 2. Technical Spike Questions

- **Q1 (Living Spec status enum)**: Should all Living Spec kinds (`CAP`, `UC`, `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`)
  standardize on `active | retired` or retain `draft | active | retired`?
- **Q2 (Terminal handling & migration)**: How should existing `deprecated` Living Spec documents migrate to `retired`,
  and which `Kind.terminal_statuses` values exclude a document from active evidence, active lint, and default
  `devkit docs list` output?
- **Q3 (`ARCH` `FormatScope` & ADR updates)**: What `FormatScope` should `ARCH` use in `RULE-spec-format`
  (`CAP-GOV-spec-rules`), and what amendments or supersessions are needed for `ADR-terminal-statuses-are-historical` and
  `ADR-formal-role-document-identities`?

## 3. Proposed Design & Impact

- **Unified Living Spec status enum**: Standardize frontmatter `status` across `CAP`, `UC`, `ARCH`, `UX`, `DESIGN`,
  `DOMAIN`, and `OPS` in `CAP-DOCS-document-model` and `packages/devkit-docs/src/devkit_docs/features/documents/kinds.py`,
  keeping work-progress statuses (`planned`, `reviewing`, `accepted`, `in-progress`, `completed`, `done`, `dropped`)
  strictly on work documents (`MS`, `PROP`, `SPEC`).
- **Consistent terminal handling**: Populate `Kind.terminal_statuses` consistently across Living Spec kinds so retired
  documents become historical and are excluded from active evidence, active lint, and default `devkit docs list` views.
- **Format validation**: Enforce the unified status enum and settled `ARCH` `FormatScope` in `RULE-spec-format`
  (`CAP-GOV-spec-rules`, `packages/devkit-docs/src/devkit_docs/features/governance/`).
- **Templates, instructions, and ADRs**: Update `docs` bundle templates and writing instructions
  (`packages/devkit-docs/src/devkit_docs/bundles/docs/`) and revise `ADR-terminal-statuses-are-historical` /
  `ADR-formal-role-document-identities` as needed via new superseding ADRs under `docs/decisions/`.
- **Viewer status display**: Align `devkit-viewer` (`CAP-VIEW-repository-viewer`, `packages/devkit-viewer/`) status
  labels and filters with the unified Living Spec lifecycle vocabulary.

### Non-Goals

- **Scope Excluded**: Redesigning the `devkit-viewer` UI beyond keeping its status labels and filters consistent with
  the unified Living Spec status model.
- **Scope Excluded**: Changing contract evidence tokens, `[review]`/`[planned: <ID>]` rule markers, or deleting
  existing ADRs / rewriting historical `specs/`.

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `devkit spec proposal padr living-spec-status-unification "<title>" --summary "<Y-statement>"`
  records a PADR in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept living-spec-status-unification --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged; an eligible draft may instead be
  accepted with `--direct` on the base. Development starts with
  `devkit spec proposal handoff living-spec-status-unification`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-living-spec-status-unification --discard` deletes the Planning branch unmerged.
