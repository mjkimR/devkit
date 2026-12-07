---
id: PROP-active-work-cli-overlay
title: Compute active proposal and spec overlays in devkit docs lookup
summary: "Compute and display a 1:N overlay of active proposal and spec work targeting capability and Living Spec document IDs on demand in devkit docs show and browse commands without editing shared capability files."
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-05
target_area: capabilities/documents/
priority: high                        # critical | high | medium | low
size: M                               # S | M | L | XL (XL: would need two or more specs or task kinds; decompose before Planning)
planning_effort: medium               # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
milestone: MS-living-spec-status-simplification
depends_on: [PROP-opt-in-contract-evidence]
boundaries:
  owns:
    - docs/capabilities/documents/CAP-DOCS-document-lookup.md
    - docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    - docs/capabilities/delivery/CAP-DLV-proposal-planning.md
    - docs/capabilities/delivery/CAP-DLV-spec-bundles.md
    - docs/decisions/
    - .devkit/architecture.toml
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/tests/
    - packages/devkit-spec/pyproject.toml
    - packages/devkit-spec/src/devkit_spec/features/proposals/
    - packages/devkit-spec/src/devkit_spec/features/policy/
    - packages/devkit-spec/src/devkit_spec/features/scope/
    - packages/devkit-spec/src/devkit_spec/features/entrypoints/
    - packages/devkit-spec/tests/
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
decomposed_from: PROP-living-spec-status-simplification
workflow: sdd-proposal
---

# [PROP-active-work-cli-overlay] Compute active proposal and spec overlays in devkit docs lookup

## 1. Background & Hypothesis

Today, visibility into which proposal or spec is changing a capability rule relies on embedding `PROP`/`SPEC` work IDs
in shared `docs/capabilities/` files via `[planned: PROP-...]` / `[planned: SPEC-...]` markers and rewriting those IDs
at handoff. That work-ID coupling serializes Proposal Planning on shared areas, creates merge conflicts across
concurrent work, and introduces `spec-review`↔`spec-sync` ordering traps.

**Hypothesis**: Computing a document-level (`CAP` and Living Spec document IDs) 1:N overlay of active `PROP` and `SPEC`
items on demand—surfacing it on `devkit docs show <CAP ID>[#<slug>]` and relevant browse commands—gives agents accurate
active-work visibility in both text and JSON output without mutating shared capability files, avoiding pre-creation
`<CAP ID>#<slug>` rule citations disallowed by `RULE-document-reference` and ignoring broad `boundaries.owns` directory
prefixes (such as `docs/capabilities/`). Because on `main` active `SPEC` units (`planned`/`in-progress`) live
exclusively on `dev-<slug>` branches and `reviewing` proposals (`target-docs.md`) live on `plan-<slug>` branches, a
workflow-neutral overlay contract in `devkit_docs.features.documents` backed by a `devkit-spec` entry-point provider
(with base `DocumentIndex` incoming non-terminal refs as fallback) delivers cross-branch visibility with zero reverse
dependency from `devkit-docs` on `devkit-spec`—enabling `PROP-decouple-planned-rule-markers` to remove embedded
`PROP`/`SPEC` work IDs and handoff rewrites.

## 2. Technical Spike Questions

- **Q1 (Active-work discovery & document-level matching)**: How should active-work matching resolve a 1:N list of active
  `PROP` and `SPEC` items at the document level (`CAP` and Living Spec document IDs)—without relying on pre-creation
  `<CAP ID>#<slug>` rule citations (prohibited under `RULE-document-reference`) or falsely matching broad directory
  prefixes in `boundaries.owns` (such as `docs/capabilities/`)—and discover work across `main` and local branches given
  that on `main` active `SPEC` units (`planned`/`in-progress`) live exclusively on `dev-<slug>` branches and `reviewing`
  proposals (`target-docs.md`) live on `plan-<slug>` branches?
- **Q2 (Output contract & JSON schema)**: What exact text and `--format json` output structure should carry the 1:N
  document-level active `PROP`/`SPEC` overlay in `devkit docs show <CAP ID>[#<slug>]` and browse commands
  (`CAP-DOCS-document-lookup`, `CAP-DOCS-contract-evidence`, revising `ADR-rule-show`) while keeping default agent
  output bounded?
- **Q3 (Coexistence with inline markers)**: How should the computed active-work overlay coexist cleanly with remaining
  `[planned: <ID>]` work-ID markers until `PROP-decouple-planned-rule-markers` lands, and alongside bare `[planned]` /
  `[partial]` progress markers afterward?
- **Q4 (Cross-branch discovery & extension boundary)**: Given that `devkit-docs` must not depend on or reverse-import
  `devkit-spec`, how should `devkit_docs.features.documents` define a workflow-neutral overlay contract (consumable by
  both `documents` browse and `evidence` `show` without a feature cycle, with base `DocumentIndex` incoming non-terminal
  refs as fallback) following the `devkit.docs.status_overlay` entry-point pattern, and how should `devkit-spec`
  register the provider reading base proposals plus local `plan-*`/`dev-*` branches/worktrees (`target-docs.md`
  `targets`, `reconcile.md` targets, explicit document paths in `boundaries.owns`, and document references)?

## 3. Proposed Design & Impact

- **Workflow-neutral overlay contract & cross-branch `devkit-spec` provider**: Define a workflow-neutral overlay
  contract in `devkit_docs.features.documents` (consumable by both `documents` browse and `evidence` `show` without a
  feature cycle, with base `DocumentIndex` incoming non-terminal refs as fallback) following the
  `devkit.docs.status_overlay` entry-point pattern (`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`,
  `.devkit/architecture.toml`), with zero reverse dependency from `devkit-docs` on `devkit-spec`. In `devkit-spec`
  (`packages/devkit-spec/pyproject.toml`, `features/proposals/`, `features/policy/`, `features/scope/`,
  `features/entrypoints/`, `CAP-DLV-proposal-planning`, `CAP-DLV-spec-bundles`), register the provider reading base
  proposals plus local `plan-*`/`dev-*` branches/worktrees—since on `main` active `SPEC` units (`planned`/`in-progress`)
  live exclusively on `dev-<slug>` branches and `reviewing` proposals (`target-docs.md`) live on `plan-<slug>`
  branches—extracting `target-docs.md` `targets`, `reconcile.md` targets, explicit document paths in `boundaries.owns`,
  and document references.
- **Document-level 1:N active-work matching**: Scope active-work overlay matching in
  `packages/devkit-docs/src/devkit_docs/features/documents/`, `features/evidence/`, and the `devkit-spec` provider to
  document-level (`CAP` and Living Spec document IDs) with a 1:N list of active `PROP` and `SPEC` items—noting that
  proposals and specs cannot cite undeclared new `<CAP ID>#<slug>` rule IDs before creation under
  `RULE-document-reference` and broad directory prefixes in `boundaries.owns` (such as `docs/capabilities/`) must not
  falsely match every document.
- **CLI lookup & browse integration**: Extend `devkit docs show <CAP ID>[#<slug>]` (surfacing the document-level 1:N
  overlay on both capability and rule lookups) and relevant browse commands under `CAP-DOCS-document-lookup` and
  `CAP-DOCS-contract-evidence` to include the computed active-work overlay in deterministic text and `--format json`
  output.
- **ADR update**: Revise `ADR-rule-show` via a superseding ADR under `docs/decisions/` documenting the computed
  active-work overlay contract.

### Non-Goals

- **Scope Excluded**: Adding a package dependency or reverse import from `devkit-docs` to `devkit-spec`.
- **Scope Excluded**: Removing embedded `PROP`/`SPEC` work-ID syntax from `[planned]` markers, `Replaces **<old>**.`
  rewrites, `spec-planned-rules`, handoff rewrites, or `settle-conflicts` (handled in
  `PROP-decouple-planned-rule-markers`).
- **Scope Excluded**: Storing generated overlay state in `docs/` or mutating capability files during lookup.
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or rewriting historical `specs/`.

## 4. Lifecycle & Retirement Criteria

- Preliminary decisions: `devkit spec proposal padr active-work-cli-overlay "<title>" --summary "<Y-statement>"`
  records a PADR in `decisions/`.
- On acceptance (`plan-accept`): `devkit spec proposal accept active-work-cli-overlay --by user` records
  `gate:plan-accept` and `status: accepted`, then the Planning branch is merged; an eligible draft may instead be
  accepted with `--direct` on the base. Development starts with `devkit spec proposal handoff active-work-cli-overlay`.
- On rejection: one base commit deletes this proposal and keeps lasting rejection ADRs, research, open feedback, and
  prerequisite dispositions with the user's decision and reason in the commit message; then
  `devkit worktree finish plan-active-work-cli-overlay --discard` deletes the Planning branch unmerged.
