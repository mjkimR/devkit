---
id: PLAN-area-status-rollup-and-adr-traces
spec: SPEC-area-status-rollup-and-adr-traces
---

# Technical Plan: `SPEC-area-status-rollup-and-adr-traces` Computed Area Status Rollup and ADR Outcome Traces

## 1. Constitution & Invariant Review

None conflicts. `ADR-area-rollup` (accepted at handoff) records the command and its placement and supersedes clause 5
of `ADR-active-work-overlay` in part; its pointer line already exists. The design keeps `ARCH-05-2-components`: no
devkit-docs import of devkit-spec, no new entry-point group, no new feature or feature edge (the `evidence` feature
already depends on `documents`; `governance` already depends on `documents`). `ADR-rule-markers` chose a
`devkit.hygiene` extension over a hygiene-phase rule for planned notices; the trace notice follows it, so no
`RULE-*` is added. `CAP-DOCS-document-lookup#no-overlay-without-a-provider` holds: the rollup reads active work only
through the existing providers.

## 2. Architecture Overview & Impact

- Target Area: `capabilities/documents/`.
- Target Docs Blueprint: `PROP-area-status-rollup-and-adr-traces-target` (Living Spec targets for this plan and
  reconcile.md).
- `devkit_docs.features.documents`: a pure trace parser (`models/traces.py`), a file reader for decisions
  (`repositories/traces.py`) and the trace state against the index (`services/traces.py`), exported from the feature
  package (`outcome_traces`, `decision_traces`, `trace_state`, `replacement`, `targets_into`, `OutcomeTrace`,
  `TraceTarget`, `RESTATED`, `STALE`, `TRACE_STATES`). Exporting from the package root, which every feature may
  import, needs no `public_modules` entry (assumption recorded: the blueprint's conditional `public_modules` addition
  does not apply).
- `devkit_docs.features.evidence`: `usecases/area.py` (`AreaRollupUseCase`) and `cli/area.py` (`area_cmd`), mounted
  in `devkit_docs.cli`; `models/errors.py` gains `UNCOLLECTED_CAUSES`, shared with `show`.
- `devkit_docs.features.governance`: `usecases/adr_traces.py` (`StaleTraceNoticesUseCase`, entry point
  `stale_traces`), registered as `devkit.hygiene` `docs-adr-traces` in `packages/devkit-docs/pyproject.toml`.
- `devkit_docs.base.errors`: `AreaUnknownError` (`DOCS_AREA_UNKNOWN`) and `AdrTracePlannedStaleNotice`
  (`DOCS_ADR_TRACE_PLANNED_STALE`).
- Planned boundaries: `docs/capabilities/documents/`, `docs/capabilities/governance/`,
  `docs/architecture/ARCH-05-2-components.md`, `docs/decisions/2026-12/20261209-area-rollup.md` (reference repair
  only), `packages/devkit-docs/src/devkit_docs/`, `packages/devkit-docs/tests/`, `packages/devkit-docs/README.md`,
  `packages/devkit-docs/pyproject.toml`. Excluded: `packages/devkit-viewer/`, `packages/devkit-spec/`, the docs bundle's
  `instructions/` and `subagents/` and their tests.

## 3. Component & Interface Design

```text
devkit docs area AREA ── evidence.cli.area ── AreaRollupUseCase
                                                 ├─ DocumentIndex + namespaces (documents)
                                                 ├─ decision_traces / trace_state (documents)
                                                 ├─ CollectEvidenceUseCase (only --with-evidence)
                                                 └─ collect_active_work (only --active-work)
devkit rules check -p hygiene ── devkit.hygiene docs-adr-traces ── StaleTraceNoticesUseCase ── trace_state
```

```text
devkit docs area AREA [--with-evidence] [--active-work] [--namespace NAME | --all-namespaces] [-w DIR] [--format text|json]
[AREA_SUMMARY: <area> caps= active= planned= rules= planned_rules= partial_rules= docs= adrs= ops=]
[AREA_CAP: <CAP ID> status= rules= planned= partial= linked= unlinked= entrypoints= active_work=]
[AREA_DOC: <ID> kind= status= active_work= path=]
[AREA_DECISION: <ADR ID> status= traces= planned_traces= stale_traces= path=]
[AREA_OPS: <OPS ID> status= path=]
JSON: {"area", "summary", "capabilities", "documents", "decisions", "operations", "notices"}
```

- Membership: current documents of the selection whose `area` equals the argument case-insensitively; capabilities by
  ID, other documents in kind-table order, then ID. `AREA_SUMMARY` names the area as the first carrying document writes
  it.
- Counts: a capability's rules are its rules with a slug; `planned` and `partial` are computed statuses
  (`CAP-DOCS-contract-evidence#computed-status`), so every rule of a `status: planned` capability is planned; `linked`
  and `unlinked` come only from one collection over the area's capabilities; an uncollected rule counts for neither.
- Decisions: current `accepted` ADRs whose `outgoing` references or parsed traces target an area document; `traces` is
  the number of traces with a target in the area, `planned_traces`/`stale_traces` their states.
- Operations: current OPS documents named in an area document's `related_operations` or referencing an area document.
- Trace record: `OutcomeTrace(item_line, line, text, targets, keyword, planned)`, `TraceTarget(document, backticked,
  slugs, titles, drafts, section)`; state `restated | planned | stale`. The fix text is
  `→ <backticked targets> (<keyword>)`.

Fact owners (`living-spec-writing`): the sentinels, JSON keys and `DOCS_AREA_UNKNOWN` are owned by
`CAP-DOCS-document-lookup`; the trace grammar, trace states and `DOCS_ADR_TRACE_PLANNED_STALE` by
`CAP-DOCS-document-model`; the hygiene extension's registration is listed by `CAP-GOV-evaluation-lifecycle`.

## 4. Error Handling & Edge Cases

- Unknown area: `DOCS_AREA_UNKNOWN` (`INPUT_ERROR`, exit `2`), `[FIX]` listing the selection's areas; index problems
  ride on the refusal as notices.
- `--namespace` with `--all-namespaces` or an unknown namespace: `ARGUMENT_INVALID` (exit `2`), as `list`.
- A collection that cannot run: `RULE_EVIDENCE_UNCOLLECTED` warning, counts `-`; unavailable sources keep their
  `EVIDENCE_SOURCE_UNAVAILABLE` warning.
- Active-work providers: `DOCS_OVERLAY_FAILED` (warning) and `DOCS_ACTIVE_WORK_PARTIAL` (notice) as in `list`.
- A decision file that cannot be read yields no trace; malformed frontmatter yields none.
- Hygiene: an extension that raises becomes the runner's `HYGIENE_EXTENSION_FAILED`; the notice never fails the run.

## 5. Design, Domain and Operations Impact

- Design: unaffected; no design document covers `devkit docs` lookup (`devkit docs list design --area documents`
  returns none).
- Domain: unaffected; "area" and "trace" keep their existing senses; no glossary term changes.
- Operations: unaffected; a read-only command and a notice, with no deployment or runbook change.

## 6. Verification & Test Plan

- Unit: `packages/devkit-docs/tests/unit/features/documents/test_traces.py` (AC-10).
- Integration: `tests/integration/features/documents/test_trace_state.py` (AC-11),
  `tests/integration/features/governance/test_adr_traces.py` (AC-12),
  `tests/integration/features/evidence/test_area.py` (AC-01 to AC-09).
- Commands: `uv run ruff check`, `uv run ruff format --check`, the type check of `docs/development/setup.md`,
  `just test-affected` (with its `mode=full` fallback), `uv run devkit rules check`, `uv run devkit sync --check`,
  `uv run devkit generated check`. Reused results: none.
