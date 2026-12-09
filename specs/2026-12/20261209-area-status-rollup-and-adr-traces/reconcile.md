---
reconcile_id: REC-area-status-rollup-and-adr-traces
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
    resolution: modified
  - file: docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/decisions/2026-12/20261209-area-rollup.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-active-work-overlay.md
    resolution: modified
  - file: packages/devkit-docs/README.md
    resolution: modified
formal_docs:
  design: "none: no design document covers devkit docs lookup or ADR trace parsing; devkit docs list design --area documents returns none"
  domain: "none: no domain term is introduced or renamed; area and trace keep their existing senses"
  operations: "none: a read-only command and a non-blocking hygiene notice; no deployment, configuration or runbook changes"
---

# [REC-area-status-rollup-and-adr-traces] Reconcile: Computed Area Status Rollup and ADR Outcome Traces

## Living Spec changes

- `CAP-DOCS-document-lookup`: summary and section 1 name five commands; Scope adds the rollup; `entrypoints` add
  `features/evidence/cli/area.py` and `features/evidence/usecases/area.py`; section 3.7 names `area --active-work`
  beside `show` and `list --active-work`; new section 3.8 writes the nine rule drafts of `target-docs.md` as current
  rules (`CAP-DOCS-document-lookup#area-rollup`, `#area-membership`, `#unknown-area`, `#capability-rows`,
  `#evidence-opt-in`, `#related-decisions`, `#related-operations-guides`, `#area-active-work`,
  `#area-notices-never-fail`) plus the ordering facts; section 4 adds usage, the sentinels, the JSON keys, the exit
  code and the `DOCS_AREA_UNKNOWN` row, and extends `ARGUMENT_INVALID`, `DOCS_OVERLAY_FAILED` and
  `DOCS_ACTIVE_WORK_PARTIAL` to `area`.
- `CAP-DOCS-document-model`: new subsection "Decision outcome traces" with the four rule drafts as current rules
  (`CAP-DOCS-document-model#outcome-traces`, `#prose-arrows-ignored`, `#trace-state`, `#stale-trace-notice`) and the
  bounding grammar; section 4.3 row `DOCS_ADR_TRACE_PLANNED_STALE`; section 4.4 the trace library API; `entrypoints`
  add `features/governance/usecases/adr_traces.py`.
- `CAP-DOCS-contract-evidence`: section 4 rows `EVIDENCE_SOURCE_UNAVAILABLE` and `RULE_EVIDENCE_UNCOLLECTED` name
  `area --with-evidence` beside `show`. No rule change.
- `CAP-DOCS-namespaces`: section 4.2 option rows name `devkit docs area`. No rule change.
- `CAP-GOV-evaluation-lifecycle`: section 3 Hygiene extensions names the `docs-adr-traces` extension. No rule change.
- `ARCH-05-2-components`: the active-work line names `devkit docs area --active-work`; the workflow-neutral paragraph
  lists the non-blocking stale-trace notice among the reporters of stale planned direction.
- `ADR-area-rollup`: reference repair only (spec-sync step 1); the four draft citations now cite the written rule
  IDs. Its decision is unchanged.
- `ADR-active-work-overlay`: the "Superseded in part by `ADR-area-rollup`" pointer written at handoff; checked
  against the statement in `ADR-area-rollup` (same text). Not edited in Development.
- `packages/devkit-docs/README.md` (support file): lists `area` and the hygiene extension.

## Planned direction

The targeted documents hold no `[planned]` rule and no `status: planned` frontmatter; nothing to activate.

## Use cases

No use case changes: the rollup is a lookup an agent runs inside `UC-find-the-right-documents`; no step changes its
actor or outcome.

## Deferred work and source feedback

- Deferred by Planning to follow-up drafts that already exist: `PROP-volatile-remarks-store`,
  `PROP-area-blockers-overlay`, `PROP-viewer-area-status-view`.
- `FB-arch-hook-row-omits-hygiene-providers`: stays open (out of this spec's scope; `ARCH-04-1-ecosystem-boundaries`
  not owned). The new provider widens the drift it reports.
- `FB-decision-trace-for-drafted-rule-unspecified`: stays open; the `decision-writing` instruction is outside this
  spec's write scope. The parser already reads the draft-cited form it proposes.
- The 46 existing stale traces stay in place (Planning decision 7); a session task may repair them as reference
  repairs after the notice lands.

## Entrypoints

`devkit spec entrypoints derive` candidates reviewed: the CAP entrypoints were written by hand as the doorway files
(the `area` CLI and use case for `CAP-DOCS-document-lookup`, the hygiene use case for `CAP-DOCS-document-model`, whose
existing `features/documents/` directory entry already covers the parser). Helper and test paths rejected.
