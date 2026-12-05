---
id: MS-living-spec-status-simplification
title: Simplify Living Spec status model and contract evidence
summary: "Shifts Living Spec to a Doc-first model with unified planned/active/retired statuses and bare planned/partial rule markers, makes contract evidence opt-in and scope-aware, and replaces work-ID coupling with CLI active-work overlays; done when all six proposals land."
status: planned
created_at: 2026-12-05
depends_on: []
---

# [MS-living-spec-status-simplification] Simplify Living Spec status model and contract evidence

## Goal

Advances `ARCH-01-introduction-and-goals` §1.2 (Repository Governance & Deterministic Verification), §1.3 (Delivery
Workflow Orchestration), and §2 (Agent-First Design Philosophy — Bounded context). Shifts the Living Spec from strict
current-state-only lock-in to **Doc-first design and contract documents** (`status: planned | active | retired` and bare
`[planned]` / `[partial]` capability rule markers) so chained design and single-document partial-implementation tracking
work naturally without requiring an existing `PROP` or `SPEC` ID, while cutting heavy coupling, annotation, and
merge-conflict overhead and keeping high-ROI rule-level addressing and lightweight on-demand CLI visibility.

This milestone enforces a strict **layer responsibility separation**: `devkit-docs` remains workflow-neutral (minimal
structural and reference checks, unified status schema, bare `[planned]`/`[partial]` parsing, and factual CLI
lookup/overlays with no reverse import of `devkit-spec`), while consumer layers (`devkit-spec`, `devkit-adaptive`,
`hygiene`, and the `drift-reconciliation` playbook) absorb drift through lightweight, non-blocking guidance and periodic
cleanup rather than migrating blocking coverage or drift gates into consumer workflows.

## Exit condition

- All Living Spec kinds (`CAP`, `UC`, `ARCH`, `UX`, `DESIGN`, `DOMAIN`, `OPS`) share a unified, validated frontmatter
  `status` vocabulary (`planned | active | retired`, with spike decision on `draft`) and consistent `retired` terminal
  handling, keeping execution-workflow statuses strictly on work documents (`MS`, `PROP`, `SPEC`) and aligned in
  `devkit-viewer`.
- Contract evidence is opt-in, reports honest link-presence tokens (`linked`/`unlinked` or `covered`/`uncovered`)
  instead of `implemented`/`unverified`, uses a non-blocking default `devkit-contract` pytest plugin, routes external
  sources by scope with graceful degradation (plus CI verification for frontend Vitest contract tags when present), and
  retires `[review]` inline rule markers and mandatory 100% coverage audits.
- Bare `[planned]` and `[partial]` capability rule markers remain decoupled from `PROP`/`SPEC` work IDs—retiring
  `[planned: <ID>]` syntax, `PROP-`→`SPEC-` planned-rule handoff rewrites, `planned-rules` derived worker scope,
  `Replaces **<old>**.` rewrites, `settle-conflicts`, and 9-step unmerged rejection surgery—while `devkit docs show`
  computes live `PROP`/`SPEC` active-work overlays (without introducing a reverse dependency from `devkit-docs` on
  `devkit-spec`) alongside rule text, ADRs, entrypoints, and opt-in test links, and `devkit docs evidence` summarizes
  active (`linked`/`unlinked`), `partial`, and `planned` counts per area with a non-blocking drift notice when a
  `[planned]` rule already has linked tests.
- Cross-cutting guidance, bundle seed files, glossary, reference docs, and reciprocal ADR supersession metadata are
  reconciled with the Doc-first design and contract model and the layer responsibility separation (`devkit-docs` stays
  minimal and workflow-neutral; consumer workflows mitigate drift non-blockingly).
- All six proposals decomposed from the original draft are delivered.

## Non-goals

- **Scope Excluded**: Removing `<CAP ID>#<slug>` rule addressing (`RULE-capability-rule-ids`), document and rule
  reference checks (`RULE-document-reference`), or on-demand `devkit docs resolve`, `devkit docs refs`, and
  `devkit docs show` navigation.
- **Scope Excluded**: Introducing a reverse dependency from `devkit-docs` on `devkit-spec`, or migrating blocking
  coverage or drift gates into consumer workflows (`devkit-spec`, `devkit-adaptive`, `hygiene`, or
  `drift-reconciliation`).
- **Scope Excluded**: Executing test suites during `devkit docs evidence` collection or storing test-run results or
  per-rule verification SHAs in the repository.
- **Scope Excluded**: Deleting existing ADRs in `docs/decisions/` or retroactively rewriting historical `specs/` records
  (superseded decisions keep their historical record with supersession links).
- **Scope Excluded**: Redesigning `devkit-viewer` beyond keeping its status labels and filters consistent with the
  simplified Living Spec status model.
- **Scope Excluded**: Closing or changing the status of `MS-capability-contract-status` inside a Development spec
  (milestone lifecycle changes stay Backlog-only on the user's decision).

## Completion review

Decomposition: pending
Direct proposal work: pending
