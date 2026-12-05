---
id: MS-living-spec-status-simplification
title: Simplify Living Spec status model and contract evidence
summary: "Simplifies Living Spec frontmatter statuses, retires inline review and planned rule markers in favor of a dynamic CLI active-work overlay, and repositions contract evidence as opt-in with graceful external sources; done when all six decomposed proposals are delivered."
status: planned
created_at: 2026-12-05
depends_on: []
---

# [MS-living-spec-status-simplification] Simplify Living Spec status model and contract evidence

## Goal

Advances `ARCH-01-introduction-and-goals` §1.2 (Repository Governance & Deterministic Verification), §1.3 (Delivery
Workflow Orchestration), and §2 (Agent-First Design Philosophy — Bounded context). Simplifies the Living Spec status
model and contract evidence system to cut annotation, process, and merge-conflict overhead while retaining high-ROI
rule-level addressing and lightweight, on-demand CLI visibility into active work and contract links.

## Exit condition

- All Living Spec kinds share a unified, validated frontmatter `status` vocabulary with consistent historical terminal
  handling, keeping work-progress statuses strictly on work documents (`MS`, `PROP`, `SPEC`) and aligned in
  `devkit-viewer`.
- Contract evidence is opt-in, reports honest link-presence status tokens, uses a non-blocking default `devkit-contract`
  pytest plugin, routes external sources by scope with graceful degradation (plus CI verification for frontend Vitest
  contract tags when present), and retires `[review]` inline rule markers and mandatory coverage audits.
- Dynamic on-demand CLI overlays in `devkit docs show` and relevant browse commands surface active `PROP` and `SPEC`
  work targeting a capability or rule without editing shared capability files, replacing inline `[planned: <ID>]`
  markers and simplifying proposal conflict and rejection handling.
- Cross-cutting guidance, bundle seed files, glossary, reference docs, and reciprocal ADR supersession metadata are
  reconciled with the simplified model.
- All six proposals decomposed from the original draft are delivered.

## Non-goals

- **Scope Excluded**: Removing `<CAP ID>#<slug>` rule addressing (`RULE-capability-rule-ids`), document and rule
  reference checks (`RULE-document-reference`), or on-demand `devkit docs resolve`, `devkit docs refs`, and
  `devkit docs show` navigation.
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
