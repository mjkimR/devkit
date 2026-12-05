---
id: PROP-active-work-cli-overlay
title: Compute active proposal and spec overlays in devkit docs lookup
summary: "Compute and display active proposal and spec work targeting a capability or rule on demand in devkit docs show and browse commands without editing shared capability files."
status: draft                         # draft | reviewing | accepted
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
    - docs/decisions/2026-12/
    - packages/devkit-docs/src/devkit_docs/features/documents/
    - packages/devkit-docs/src/devkit_docs/features/evidence/
    - packages/devkit-docs/tests/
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

**Hypothesis**: Computing live `PROP` and `SPEC` overlays on demand in `devkit docs show` and relevant browse commands
gives agents accurate active-work visibility in both text and JSON output without mutating shared capability files—so
bare `[planned]` / `[partial]` markers in capability docs no longer need embedded `PROP`/`SPEC` work IDs or handoff
rewrites (the prerequisite for `PROP-decouple-planned-rule-markers`).

## 2. Technical Spike Questions

- **Q1 (Active-work discovery sources)**: How should `devkit docs show` and relevant browse commands resolve active
  (non-terminal) `PROP` and `SPEC` work targeting a capability or `<CAP ID>#<slug>` rule (e.g., via `target-docs.md`,
  `boundaries.owns`, `targets`, or `spec.md` references) without reading or editing shared `docs/capabilities/` files?
- **Q2 (Output contract & JSON schema)**: What exact text and `--format json` output structure should carry active
  proposal/spec overlays in `devkit docs show` and browse commands (`CAP-DOCS-document-lookup`,
  `CAP-DOCS-contract-evidence`, revising `ADR-rule-show`) while keeping default agent output bounded?
- **Q3 (Coexistence with inline markers)**: How should the computed active-work overlay coexist cleanly with remaining
  `[planned: <ID>]` work-ID markers until `PROP-decouple-planned-rule-markers` lands, and alongside bare `[planned]` /
  `[partial]` progress markers afterward?
- **Q4 (Workflow-neutral boundary & extension mechanism)**: Given the architectural constraint that `devkit-docs` must
  not depend on or reverse-import `devkit-spec`, what portion of active-work overlays should be computed strictly from
  `devkit-docs`'s own document index (for example, incoming non-terminal `proposal`/`spec` refs), and what—if
  anything—should flow through an opt-in consumer extension point following the existing `devkit.docs.status_overlay`
  entry-point pattern?

## 3. Proposed Design & Impact

- **Layer-separation constraint**: `devkit-docs` must remain workflow-neutral and must not depend on or reverse-import
  `devkit-spec` to compute active-work overlays (`ARCH-04-1-ecosystem-boundaries`, `ARCH-05-2-components`). Compute
  overlays strictly from `devkit-docs`'s own document index (e.g., incoming non-terminal `proposal`/`spec` refs) or an
  opt-in consumer extension point following the existing `devkit.docs.status_overlay` entry-point pattern.
- **On-demand active-work index**: Build a read-only lookup in `packages/devkit-docs/src/devkit_docs/features/documents/`
  and `features/evidence/` that maps capabilities and `<CAP ID>#<slug>` rules to active `PROP` and `SPEC` documents
  (excluding terminal/completed work) while respecting the `devkit-docs` boundary above.
- **CLI lookup & browse integration**: Extend `devkit docs show` (both capability and rule lookup) and relevant browse
  commands under `CAP-DOCS-document-lookup` and `CAP-DOCS-contract-evidence` to include the computed active-work overlay
  in deterministic text and `--format json` output.
- **ADR update**: Revise `ADR-rule-show` via a superseding ADR under `docs/decisions/2026-12/` documenting the computed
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
