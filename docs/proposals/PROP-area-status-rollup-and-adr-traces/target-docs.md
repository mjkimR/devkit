---
id: PROP-area-status-rollup-and-adr-traces-target
title: Target Living Spec Structure for PROP-area-status-rollup-and-adr-traces
status: draft
proposal: PROP-area-status-rollup-and-adr-traces
created_at: 2026-12-09
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-namespaces.md
  - file: docs/capabilities/governance/CAP-GOV-evaluation-lifecycle.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/decisions/2026-12/20261207-active-work-overlay.md
---

# [Blueprint] PROP-area-status-rollup-and-adr-traces: Target Living Spec Structure for Computed Area Status Rollup and ADR Outcome Traces

This document defines the target blueprint of the Living Spec changes proposal PROP-area-status-rollup-and-adr-traces
makes if it is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment
during implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and
reconcile.md targets.

The blockers layer is deferred to the follow-up draft `PROP-area-blockers-overlay`; nothing below drafts it.

---

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-DOCS-document-lookup`

Summary (section 1): five commands instead of four, naming `devkit docs area`; the active-work overlay is computed for
`show`, `list --active-work` and `area --active-work`. `entrypoints`: add the evidence-feature `area` CLI module. Scope
(section 2): add the `devkit docs area` rollup as an In-Scope item.

New section **3.8 Area Rollup (`devkit docs area AREA`)**:

1. **Area rollup**: WHEN `devkit docs area AREA` runs, devkit-docs MUST compute the area's rollup from the document
   index of the selected namespaces on that call and MUST NOT write a file, fetch, or create, move or delete a Git ref.
2. **Area membership**: the rollup MUST select as the area's documents every current indexed document whose frontmatter
   `area` equals `AREA` case-insensitively, and MUST NOT match a substring.
3. **Unknown area**: IF no indexed document of the selected namespaces, historical ones included, has the frontmatter
   `area` `AREA`, THEN `area` MUST exit `2` with `DOCS_AREA_UNKNOWN`, its `[FIX]` listing the areas those documents
   carry.
4. **Capability rows**: the rollup MUST report each area capability with its status, its rule count, its planned and
   partial rule counts by `CAP-DOCS-contract-evidence#computed-status` and its `entrypoints` count.
5. **Evidence opt-in**: WHERE `--with-evidence` is given, the rollup MUST add each capability's linked and unlinked rule
   counts from the evidence sources `CAP-DOCS-contract-evidence#evidence-report` runs; without it, the rollup MUST run
   no evidence source and report those counts as `-`.
6. **Related decisions**: the rollup MUST report every accepted decision with a reference or a parsed outcome trace (the
   **Outcome traces** draft for `CAP-DOCS-document-model`) whose target is an area document or one of its rules, with
   the count of its traces into the area and how many of those are planned and stale, and MUST leave out superseded
   decisions.
7. **Related operations guides**: the rollup MUST report every operations document that an area document lists in
   `related_operations` or that references an area document.
8. **Area active work**: WHERE `--active-work` is given, the rollup MUST attach active work to every area capability
   and other area document as `CAP-DOCS-document-lookup#active-work-providers` and
   `CAP-DOCS-document-lookup#document-level-matching` define and report each document's work IDs; without it, the
   rollup MUST NOT call an active-work provider and MUST show `active_work=-`.
9. **Area notices never fail**: notices the rollup adds MUST NOT change the exit code, also under `--strict`; a
    warning keeps the exit code of any other warning (section 4.4).

Interfaces (section 4): usage line for `devkit docs area AREA [--with-evidence] [--active-work]
[--namespace NAME | --all-namespaces] [--format text|json]`; text sentinels `AREA_SUMMARY`, `AREA_CAP`, `AREA_DOC`,
`AREA_DECISION` and `AREA_OPS` with the fields of `proposal.md` section 3.1 (no `remarks=` or `drifted=` field,
`PROP-volatile-remarks-store`; no `blockers=` field, `PROP-area-blockers-overlay`); JSON keys `area`, `summary`,
`capabilities`, `documents`, `decisions`, `operations`, `notices`; error row `DOCS_AREA_UNKNOWN` (`ERROR`,
`INPUT_ERROR`), and the `DOCS_OVERLAY_FAILED` and `DOCS_ACTIVE_WORK_PARTIAL` rows extended to name
`area --active-work` beside `list --active-work` and `show`.

### `CAP-DOCS-document-model`

New subsection **Decision outcome traces** under section 3.1, beside Decision supersession:

1. **Outcome traces**: the document model MUST read, from each list item of a decision's Decision Outcome
   section, every trace that follows `→`: one or more target document IDs, each with an optional rule fragment, section
   text, quoted rule titles (`rule "<title>"`, `rules "<a>" and "<b>"`) or drafted rule names (`the **<name>** draft`, `the **<a>** and **<b>** drafts`), the RFC 2119 keyword when present and
   whether the item marks it `(planned)` or `(planned, <KEYWORD>)`, whether the ID is backticked or plain.
2. **Prose arrows ignored**: an arrow that no ID-shaped token follows MUST yield no trace, and an arrow
   outside Decision Outcome MUST yield none.
3. **Trace state**: a trace that is marked planned or names a drafted rule (`the **<name>** draft`) MUST be `stale`
   when every rule it names resolves, by fragment or by bold rule name, to a rule of a current document that is not
   planned, or, when it names no rule, when every document it names is a current document whose status is not
   `planned`; otherwise it MUST be `planned`. Any other trace is `restated`. `RULE-*` targets are no documents and
   never make a trace stale.
4. **Stale trace notice**: WHEN a whole-workspace `devkit rules check -p hygiene` runs, devkit-docs'
   `devkit.hygiene` extension MUST report one `DOCS_ADR_TRACE_PLANNED_STALE` notice per Decision Outcome item of an
   accepted decision that holds a `stale` trace, its `[FIX]` naming the backticked trace that replaces the marker.

Interfaces (section 4.3): row `DOCS_ADR_TRACE_PLANNED_STALE` (`NOTICE`), class in `devkit_docs.base.errors`. Section 4.4
(Library): the trace parser's public function and record, exported from the `documents` feature's public module.

### `CAP-DOCS-namespaces`

Section 4.2 Options: add `devkit docs area` to the `--namespace NAME` and `--all-namespaces` rows. No rule changes.

### `CAP-GOV-evaluation-lifecycle`

Section 3, Hygiene extensions: name devkit-docs' stale-trace extension (`CAP-DOCS-document-model`, the **Stale trace
notice** draft) beside the worktree example. No rule changes.

---

## 2. Use Cases Plan (docs/usecases/)

No use case changes: the rollup is a lookup an agent runs inside existing use cases; no step changes its actor or
outcome.

---

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

- `ARCH-04-1-ecosystem-boundaries`: unaffected; no entry-point group is added (the blockers group is deferred to
  `PROP-area-blockers-overlay`). Its Extension Hooks row names devkit-spec as the only hygiene provider and already
  omits devkit-agt's `worktree-stale`; devkit-docs' `docs-adr-traces` provider widens that existing provider-list
  drift, which stays out of scope here.
- PADRs: `PADR-area-rollup` (computed rollup command and its placement).
- `ADR-active-work-overlay`: superseded in part by `PADR-area-rollup` (clause 5); it stays `accepted` and gains the
  pointer line `Superseded in part by` that `decision-writing` requires. No other existing ADR changes.
- `ARCH-05-2-components` line "delivery work reaches `devkit docs show` and `devkit docs list --active-work` only
  through": add `devkit docs area --active-work`.
- `ARCH-05-2-components` workflow-neutral paragraph: add the devkit-docs stale-trace hygiene notice (the **Stale trace
  notice** draft for `CAP-DOCS-document-model`) to the reporters of stale planned direction; it is a non-blocking
  notice, so the "no coverage or drift gate" statement holds.

---

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

- No new `RULE-*`; the trace notice is a hygiene extension, as `ADR-rule-markers` chose for planned-rule notices.
- `.devkit/architecture.toml`: no new feature or edge; add the `documents` trace-parser module to `public_modules`
  when the governance hygiene extension imports it.
- `packages/devkit-docs/README.md`: list the `area` command.

---

## 5. System Before & After Comparison (Before & After)

| Question | Before | After |
| --- | --- | --- |
| Area status | `list --area`, `evidence --area`, `refs` per capability, joined by hand | `devkit docs area AREA` |
| Decisions of an area | `refs <CAP> --direction in` per capability; unbackticked traces missed | `AREA_DECISION` from edges and parsed traces |
| Stale `(planned)` traces | found by reading ADRs | `DOCS_ADR_TRACE_PLANNED_STALE` in `rules check -p hygiene` |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Capability (lookup) | `CAP-DOCS-document-lookup` 3.8, section 4 | owner `CAP-DOCS-document-lookup` | write drafts; contract tests on `area` sentinels |
| Capability (model) | `CAP-DOCS-document-model` Decision outcome traces | owner `CAP-DOCS-document-model` | write drafts; parser unit tests over the five trace shapes and the rule-level and document-only stale cases |
| Capability (delivery) | unaffected: the blocker rules are deferred to `PROP-area-blockers-overlay` | - | none |
| Architecture | `ARCH-05-2-components` (active-work line) | owner `ARCH-05-2-components` | text edit; `RULE-architecture` |
| Design | unaffected: no design document covers `devkit docs` lookup (`devkit docs list design --area documents` returns none) | - | none |
| Domain | unaffected: no new domain term; "area" and "trace" are used in their existing senses | - | none |
| Operations | unaffected: read-only command, no deployment or runbook change | - | none |
