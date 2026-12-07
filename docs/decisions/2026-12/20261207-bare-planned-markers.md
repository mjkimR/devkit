---
id: ADR-bare-planned-markers
title: Bare planned markers without work IDs
summary: For capability rule markers, we make a bare [planned] the only valid planned form and drop the work ID from rule records, references and lookups, adding non-blocking planned-inventory notices, to stop binding contracts to work items, accepting that a planned rule no longer names its deliverer.
proposal: SPEC-decouple-planned-rule-markers
supersedes: [ADR-rule-markers, ADR-computed-rule-status, ADR-rule-show]
status: accepted
created_at: 2026-12-07
---

# [ADR-bare-planned-markers] Bare planned markers without work IDs

## 1. Context & Problem Statement

`ADR-rule-markers` made a planned rule name its work: `[planned: <PROP or SPEC ID>]`. The ID is a body reference
that handoff rewrites from `PROP-<slug>` to `SPEC-<slug>`, the rule record and parse memo keep it as `work`,
`devkit docs evidence` prints it and `devkit docs show` resolves it to `work_status` (`ADR-computed-rule-status`
clause 4, `ADR-rule-show` clauses 3, 8 and 9). The `spec-planned-rules` hygiene extension reports a planned rule
whose work is missing or ended. A bare `[planned]` is a malformed marker today
(`packages/devkit-docs/src/devkit_docs/features/documents/models/rules.py`), so a planned rule cannot be written
before a proposal or spec exists.

The milestone `MS-living-spec-status-simplification` keeps bare `[planned]`, `[partial]` and work-ID-free
`Replaces **<old>**.` and moves active-work visibility to an on-demand overlay computed from work documents
(`SPEC-active-work-cli-overlay`, a `depends_on` prerequisite still in Planning). Without a work ID, the hygiene
signal "the work that owns this rule ended" disappears, so drift needs other non-blocking signals; contract evidence
becomes opt-in (`SPEC-opt-in-contract-evidence`), so a linked test is a useful but partial signal.

At the Planning head no capability rule carries a `[planned` or `[partial` marker (historical Git `4cd1d314181b9f6827f165cbe196ee51d827a100:docs/proposals/PROP-decouple-planned-rule-markers/envelopes/scout-02.yaml`).

## 2. Decision Drivers

- A planned rule can be written without an existing proposal or spec (Doc-first authoring).
- No shared capability file changes when a work item is handed off, renamed or dropped.
- devkit-docs stays workflow-neutral: no knowledge of proposal or spec statuses in its records or lookups.
- Nothing about markers blocks a commit, CI or integration; problems surface as notices with stable codes.
- A raw read of a rule still shows that it is not built.

## 3. Considered Options

Planned marker form:

- **A. Bare `[planned]` only; any argument is a malformed planned marker (selected)**: one way to write it; a legacy
  `[planned: <ID>]` still reads as not built and surfaces as a notice.
- **B. Bare `[planned]` and `[planned: <ID>]` both valid**: two forms; the optional ID keeps looking meaningful and
  keeps the reference, rewrite and `work` machinery alive.
- **C. Keep `[planned: <ID>]`**: the current state; fails the first driver.

Drift signals once the work ID goes:

- **a. A notice when a planned rule has a counted test, a notice when a `status: planned` document's entrypoints
  all exist, a malformed-marker notice and one inventory summary (selected)**: each signal is cheap and
  non-blocking; together they catch a forgotten marker from more than one side.
- **b. Git age of each planned rule**: needs blame per rule on every hygiene run; age alone is not drift
  (`CAP-DLV-drift-reconciliation` scope), so it stays a navigation aid of the playbook.
- **c. No signal**: stale markers accumulate silently.

Where the `status: planned` entrypoint signal is reported: the devkit-spec hygiene extension (selected; consumer
layer, whole-workspace run), `devkit docs evidence` (evidence covers capability rules only) or
`RULE-code-entrypoints` (its status-aware exemptions belong to `SPEC-living-spec-status-unification`). Comparison:
`docs/materials/2026-12/20261207-decouple-planned-rule-markers/options.md` O4 and O5.

## 4. Decision Outcome

Chosen: A with signals a.

1. **Grammar**: a planned marker is a bare `[planned]` at the marker position of `ADR-rule-markers` clause 1; the
   canonical form is `N. **Name**: [planned] <rule text>`, and `[partial]` and the `Replaces **<old name>**.` first
   sentence are unchanged. → `CAP-DOCS-document-model` section 3.6, planned rule **Bare rule markers** (MUST).
2. **Lookalikes**: a `planned` bracket with any argument, a legacy `[planned: <ID>]` included, is a malformed planned
   marker: the rule still reads as not built and its text after the keyword yields no reference. →
   `CAP-DOCS-document-model` section 3.6, planned rule **Marker lookalikes with an argument** (MUST).
3. **Records**: the rule record keeps `marker` and `malformed` and loses `work`; the reference record loses `marker`
   and `RULE-document-reference` loses its marker exemption; the parse memo changes its format version. →
   `CAP-DOCS-document-model` section 3.6, planned rule **Marker record without work**, and section 3.4, planned rule
   **Parse memo without marker references** (MUST).
4. **Lookups**: `devkit docs evidence` and `devkit docs show` drop `work` and `work_status` from text and JSON. →
   `CAP-DOCS-contract-evidence` sections 3.3 and 3.5, planned rules **Status in the report without work** and
   **Rule text and status without work** (MUST).
5. **Planned rule with a test**: a `planned` rule with at least one counted test raises the notice
   `RULE_PLANNED_LINKED` in `devkit docs evidence` and `devkit docs show`, never changing the exit. →
   `CAP-DOCS-contract-evidence` section 3.4, planned rule **Planned rule with a counted test** (MUST).
6. **Hygiene**: the `spec-planned-rules` extension keeps its name and reports `SPEC_PLANNED_MALFORMED`,
   `SPEC_PARTIAL_MALFORMED`, `SPEC_PLANNED_DOCUMENT_LIVE` and one `SPEC_PLANNED_INVENTORY` summary;
   `SPEC_PLANNED_WITHOUT_WORK` and `SPEC_PLANNED_WORK_ENDED` are retired. `SPEC_PLANNED_DOCUMENT_LIVE` relies on
   `SPEC-living-spec-status-unification` letting a `status: planned` document list entrypoints not built yet. →
   `CAP-GOV-spec-rules` section 3.18,
   planned rule **Planned inventory notices** (MUST).
7. **No interface marker**: a planned rule states an unbuilt command or field in its prose; interface sections keep
   current entries only and `RULE-cli-contract` is unchanged, so no second marker system is added to non-rule
   content (`ADR-planned-direction-placement` driver "a marker is per rule").
8. **Migration**: the change that delivers this decision rewrites to `[planned]` each `[planned: <ID>]` marker on
   its base whose ID names no open proposal or spec; a marker that names open work stays as written, still read as
   planned, and that work's `spec-sync` or close settles it (`ADR-blueprint-held-direction` clause 6). A repository
   that keeps one sees a malformed planned marker and a hygiene notice whose fix defers to open work.

Supersedes in part `ADR-rule-markers`: clause 1, the canonical `[planned: <ID>]` form; clause 2, the work ID of a planned marker; clause 4, the planned lookalike forms; clause 6, the `work` field; clause 7, the marker reference; and clause 8, the codes `SPEC_PLANNED_WITHOUT_WORK` and `SPEC_PLANNED_WORK_ENDED`.

Supersedes in part `ADR-computed-rule-status`: clause 4, the `work` field of the per-area report.

Supersedes in part `ADR-rule-show`: clause 3, `work` and `work_status`; clauses 8 and 9, their text and JSON fields.

## 5. Consequences

- Good: a planned rule can be written by any task, before any work item exists, and no handoff, rename or drop
  touches capability files.
- Good: devkit-docs no longer resolves work documents for a rule lookup.
- Bad: a planned rule no longer says which work delivers it; agents find that through the active-work overlay of
  `SPEC-active-work-cli-overlay` at document level, or through a spec citing the rule.
- Bad: a stale planned rule is found by heuristics (a counted test, live entrypoints, inventory) rather than by a
  terminal work status.
- Neutral: `[partial]` and the `Replaces` sentence are unchanged.
- Follow-up: if `[review]` is still a marker when Development starts (`SPEC-opt-in-contract-evidence` not landed),
  the delivered grammar keeps its `review` sentences unchanged.

## 6. Confirmation

Unit tests of the marker parser (bare `[planned]` valid, an argument malformed, no reference from a legacy ID, slug
unchanged); a memo round trip at the new format version; `devkit docs evidence` and `devkit docs show` tests without
`work`/`work_status` and with `RULE_PLANNED_LINKED`; hygiene extension tests for the four codes; a handoff test
showing no capability file changes; after delivery `rg '\[planned: ' docs/capabilities` lists only markers that
name open work.
