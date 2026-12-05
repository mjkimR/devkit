---
id: PROP-living-spec-status-unification
title: Unify Living Spec frontmatter statuses and terminal handling
summary: "Unify Living Spec frontmatter lifecycle/readiness statuses (planned | active | retired, spike on draft) and retired terminal handling across all seven Living Spec kinds, enforce them in RULE-spec-format, and keep execution-workflow statuses restricted to work documents."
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
- Living Spec kinds (`CAP`, `UC`, `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`) do not share a single validated
  lifecycle/readiness status enum (`planned | active | retired`, optionally `draft`), and `ARCH` has an inconsistent
  `FormatScope` relative to other Living Spec kinds.
- Status ownership is blurred across document layers: Living Spec documents should own lifecycle/readiness statuses
  (`planned | active | retired`, optionally `draft`), whereas work documents (`MS`, `PROP`, `SPEC`) exclusively own
  execution-workflow statuses (`reviewing`, `accepted`, `in-progress`, `completed`, `done`, `dropped`, plus milestone
  `planned`).

**Hypothesis**: Standardizing all seven Living Spec kinds on one validated lifecycle/readiness frontmatter `status`
vocabulary (`planned | active | retired`, spike on `draft`), populating `Kind.terminal_statuses` consistently with
`retired` so retired documents become historical across lookup/search/evidence/lint, and keeping execution-workflow
statuses strictly on work documents resolves lifecycle contradictions cleanly, supports Doc-first chained design, and
aligns `devkit-viewer` status display.

## 2. Technical Spike Questions

- **Q1 (Living Spec status enum & evidence interaction)**:
  - Standardize all seven Living Spec kinds (`CAP`, `UC`, `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`) on
    `planned | active | retired`: should `draft` also be kept as a fourth value (`draft | planned | active | retired`)
    or folded into `planned`?
  - How should document-level `status: planned` interact with rule-level evidence reporting in `devkit docs evidence`
    (for example, whether unmarked rules inside a `status: planned` capability inherit `planned` display or stay
    distinct from rule-level `[planned]` markers)?
- **Q2 (Terminal handling & migration)**: How should existing `deprecated` Living Spec documents migrate to `retired`,
  and how should `retired` in `Kind.terminal_statuses` consistently exclude historical documents from active list,
  search, evidence, and lint?
- **Q3 (`ARCH` `FormatScope` & ADR updates)**: What `FormatScope` should `ARCH` use in `RULE-spec-format`
  (`CAP-GOV-spec-rules`), and what amendments or supersessions are needed for `ADR-terminal-statuses-are-historical` and
  `ADR-formal-role-document-identities`?

## 3. Proposed Design & Impact

- **Unified Living Spec status enum & ownership boundary**: Standardize frontmatter `status` across all seven Living
  Spec kinds (`CAP`, `UC`, `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`) on `planned | active | retired` (with Q1 settling
  whether `draft` stays or folds into `planned`) in `CAP-DOCS-document-model` and
  `packages/devkit-docs/src/devkit_docs/features/documents/kinds.py`. Clarify the status ownership boundary: Living Spec
  documents own lifecycle/readiness statuses, while work documents (`MS`, `PROP`, `SPEC`) exclusively own
  execution-workflow statuses (`reviewing`, `accepted`, `in-progress`, `completed`, `done`, `dropped`, plus milestone
  `planned`).
- **Consistent `retired` terminal handling**: Populate `Kind.terminal_statuses` consistently with `retired` across all
  Living Spec kinds so retired documents become historical and are excluded from active `devkit docs list`, search,
  evidence, and lint.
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
- **Scope Excluded**: Changing contract evidence link-presence tokens (`PROP-opt-in-contract-evidence`), retiring
  `[review]` markers, decoupling `[planned]` markers from work IDs (`PROP-decouple-planned-rule-markers`), or deleting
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
