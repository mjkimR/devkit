---
id: SPEC-decouple-planned-rule-markers
title: Decouple planned rule markers from work IDs and simplify proposal conflict handling
summary: Make bare [planned] the only planned rule marker and drop work IDs from rule records, references, lookups and handoff, keep proposal rule drafts in target-docs.md until Development, allow Doc-first planned authoring at sdd-session depth, and add non-blocking planned-inventory and drift notices.
status: completed
created: 2026-12-07
depends_on:
  - SPEC-active-work-cli-overlay
  - SPEC-living-spec-status-unification
decomposed_from: PROP-living-spec-status-simplification
related_capabilities: [CAP-DOCS-document-model, CAP-DOCS-contract-evidence, CAP-DOCS-document-lookup, CAP-GOV-spec-rules, CAP-DLV-delivery-workflows, CAP-DLV-proposal-planning, CAP-DLV-delivery-roles, CAP-DLV-drift-reconciliation]
related_usecases: [UC-plan-and-hand-off-a-proposal]
workflow: sdd-spec-feature
---

# [SPEC-decouple-planned-rule-markers] Decouple planned rule markers from work IDs and simplify proposal conflict handling

## 1. Problem Statement & Motivation

Handed off from the accepted proposal on 2026-12-07; the decisions are `ADR-bare-planned-markers` and
`ADR-blueprint-held-direction`.

- **Preserved Materials**: `docs/materials/2026-12/20261207-decouple-planned-rule-markers`
- **Target Docs Blueprint**: `PROP-decouple-planned-rule-markers-target` (Living Spec targets for this plan and
  `reconcile.md`)

A planned capability rule today names its work item: `[planned: <PROP or SPEC ID>]`. The ID is a body reference
with a `marker` flag, stored as `Rule.work` and in the parse memo (format 3), printed by `devkit docs evidence` and
resolved to `work_status` by `devkit docs show`; `RULE-document-reference` exempts it and handoff rewrites it from
`PROP-<slug>` to `SPEC-<slug>` through the generic ID rewrite. A bare `[planned]` is malformed, so no planned rule
can be written before a work item exists. The `spec-planned-rules` hygiene extension reports
`SPEC_PLANNED_WITHOUT_WORK` and `SPEC_PLANNED_WORK_ENDED`. Because Planning writes planned rules in the owner
capability files on `plan-<slug>`, a `planning-worker` derives a `planned-rules` write scope and Planning runs on one
capability serialize and conflict. `CAP-DLV-delivery-workflows` rule 13 raises any Living Spec change to `spec`
depth, so Doc-first design without code needs a Unit, and `drift-reconciliation` has no signal for a stale marker or
a `status: planned` document.

The landed prerequisites hold on the base: `SPEC-active-work-cli-overlay` shows open work per document (the
visibility the work ID gave), `SPEC-opt-in-contract-evidence` retired `[review]`, `SPEC_REVIEW_MALFORMED` and the
`spec-sync` evidence check, and `SPEC-living-spec-status-unification` validates `status: planned` on every Living
Spec kind.

## 2. User Stories

- **US-1**: As an agent writing direction, I want to mark a capability rule `[planned]` without an existing proposal
  or spec, so that Doc-first direction can be written by any task.
- **US-2**: As a Planning worker, I want to keep my proposal's rule changes in its `target-docs.md`, so that
  Planning runs on one capability never conflict and a closed proposal leaves nothing in capability files.
- **US-3**: As a maintainer, I want non-blocking notices for malformed markers, planned rules with tests, live
  planned documents and the planned inventory, so that stale direction surfaces without a work status.
- **US-4**: As a session executor, I want to author planned direction at `sdd-session` depth when I change no code
  and no current contract, so that Doc-first design needs no Unit.

This changes the goal of `UC-plan-and-hand-off-a-proposal` (step 3: where Planning writes rule changes).

## 3. Non-Goals

1. **Scope Excluded**: Implementing or changing the active-work overlay (`SPEC-active-work-cli-overlay`) or Living
   Spec status enums (`SPEC-living-spec-status-unification`).
2. **Scope Excluded**: Changing handoff's other ID rewrites (sibling `depends_on` and citations) or
   `devkit spec proposal settle-conflicts` and `CAP-DLV-proposal-handoff` (decision q2).
3. **Scope Excluded**: Changing the unmerged rejection procedure beyond superseding `ADR-discard-rejected-planning`
   clause 6 (decision q3).
4. **Scope Excluded**: Planned entries in interface sections or a `RULE-cli-contract` exemption (decision q4).
5. **Scope Excluded**: Migrating legacy markers that name open work (`PROP-living-spec-guidance-cleanup`), adaptive
   development (`ADR-planned-direction-placement` clause 9), deleting ADRs, rewriting historical `specs/`, the
   roadmap and the capability contract status milestone.
6. **Scope Excluded**: Git-age signals for planned rules; they stay a navigation aid of the drift playbook.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Bare planned marker is the only valid planned form

- **Given** a capability rule `1. **Name**: [planned] text`, one `1. **Name** [planned: SPEC-x] text` and one
  `1. **Name**: [planned:] text`
- **When** the document is parsed
- **Then** the first rule has `marker` `planned` and `malformed` false, the other two `marker` `planned` and
  `malformed` true, every rule keeps the slug of its bold name, no `Rule` record has a `work` field, and no reference
  is recorded for the work ID SPEC-x.

### [AC-02] References and rewrites ignore marker text

- **Given** a capability rule marked with the work ID PROP-a (a proposal that is missing or handed off to SPEC-a)
- **When** `devkit docs refs` for that ID with `--direction in --format json`, `RULE-document-reference` and the handoff ID
  rewrite run
- **Then** the capability is not listed as a source, the rule reports no violation for the marker, the rewrite leaves
  the marker text unchanged, and every reference object of `devkit docs refs --format json` has no `marker` key.

### [AC-03] Parse memo format 4

- **Given** a workspace whose `.devkit/transient/docs/document-index.json` was written with format version `3`
- **When** `DocumentIndex.load` walks the workspace
- **Then** the memo is discarded without an advisory or exit change, rewritten with `"version": 4`, rule entries
  hold `slug`, `name`, `line`, `end_line`, `marker`, `malformed` and reference entries no `marker`, and a memoized
  load returns the same rules and markers as a fresh one.

### [AC-04] Lookups without work

- **Given** a capability with a planned rule
- **When** `devkit docs evidence` and `devkit docs show <rule ID>` run in text and JSON
- **Then** `[RULE_EVIDENCE: ...]` has no `work=`, `[RULE_STATUS: ...]` no `work=` and no `work_status=`, and no
  JSON rule object has a `work` or `work_status` key; both commands exit `0`.

### [AC-05] Planned rule with a counted test

- **Given** a rule marked `[planned]` (or a malformed `[planned: X]`) with one counted collected test, and a
  `[planned]` rule without tests
- **When** `devkit docs evidence` (with `--limit 1` paging the tested rule off the page) or
  `devkit docs show <rule ID>` runs, also with `--strict`
- **Then** exactly one `RULE_PLANNED_LINKED` notice is returned per tested planned rule of the selection after
  filtering and before paging, naming the rule ID, with `[TARGET]` `<path>:<line>`, the rule keeps status
  `planned`, and the exit is `0` with and without `--strict`.

### [AC-06] Planned inventory hygiene

- **Given** a spec-bundle project with a malformed `[planned: SPEC-x]`, a malformed `[partial: x]`, a bare
  `[planned]` rule and a non-historical `status: planned` capability whose `entrypoints` all exist
- **When** `devkit rules check -p hygiene` runs the `spec-planned-rules` extension
- **Then** it returns one `SPEC_PLANNED_MALFORMED` for the first rule (its `[FIX]` naming the bare form and the
  open-work exception), one `SPEC_PARTIAL_MALFORMED`, one `SPEC_PLANNED_DOCUMENT_LIVE` targeting the document's
  path, and one `SPEC_PLANNED_INVENTORY` counting planned rules, partial rules and planned documents with the
  sorted planned-rule capability IDs as targets; it never returns `SPEC_PLANNED_WITHOUT_WORK` or
  `SPEC_PLANNED_WORK_ENDED`, reads no work status, changes no file and the exit is unaffected; a planned document
  with a missing entrypoint or no entrypoints raises no `SPEC_PLANNED_DOCUMENT_LIVE`, and a workspace with no
  planned or partial rule and no planned document gets no inventory notice.

### [AC-07] Planning writes only its proposal directory

- **Given** a Planning unit whose `target-docs.md` lists capability files in `targets`
- **When** `devkit spec worker inspect` derives its write scope
- **Then** the scope holds the proposal directory and no `planned-rules` source; and a scaffolded
  `target-docs.md` (`devkit spec proposal new --with-target-docs`) asks for rule drafts in the blueprint, not
  planned rules in owner documents.

### [AC-08] Handoff changes no capability file

- **Given** an accepted proposal PROP-a and a capability holding a legacy planned rule whose marker names PROP-a
- **When** `devkit spec proposal handoff a` runs
- **Then** the capability file is byte-identical afterwards.

### [AC-09] Guidance states the new lifecycle

- **Given** the docs, spec and catalog bundles
- **When** an agent reads their guidance
- **Then** it states bare `[planned]` with no work ID; Planning rule drafts in `target-docs.md` and a
  proposal-directory write scope; the Doc-first lane at `sdd-session` depth; that planned direction is implemented
  only when scoped; that `spec-sync` inspects planned rules and planned documents in its `reconcile.md` targets
  instead of `devkit docs refs SPEC-<slug>` and `reconcile-reviewer` reports a delivered but marked one as P2; that
  a close finds legacy rules by `rg`; and that drift review reads planned direction as direction and reports a stale
  marker as a finding; guidance tests pin these statements.

### [AC-10] Living Spec agrees

- **Given** the delivered change
- **When** the planned rules of this spec and the blueprint's non-rule changes are reflected
- **Then** no capability rule carries a marker naming this spec, `rg '\[planned: ' docs/capabilities` lists only
  rules whose marker names open work (`PROP-living-spec-guidance-cleanup`), each superseded ADR carries its
  partial-supersession pointer, and `uv run devkit rules check --ci` passes.

## 5. Assumptions

1. `SPEC-opt-in-contract-evidence` landed: `[review]` is retired and rule 15 of `CAP-DLV-delivery-workflows` no
   longer has a `spec-sync` evidence check, so the selection sentence of planned rule 20 has nothing to select and
   is dropped when the rule lands; the reconcile names that.
2. `SPEC_PLANNED_INVENTORY` with no capability holding a planned rule (only partial rules or planned documents)
   carries no `[TARGET]`.
3. An entrypoint "exists" when the workspace-relative path exists as a file or directory, the same test
   `RULE-code-entrypoints` applies.
4. `RULE_PLANNED_LINKED` reads the rule's marker only: a rule of a `status: planned` capability without a marker
   raises none, since its counted test does not contradict a document-level status.
5. No `[planned: <ID>]` marker on the base names closed work: the only legacy markers name the accepted
   `PROP-living-spec-guidance-cleanup`, which stays out of scope, so the migration rewrites nothing.

## 6. Source feedback

None carried from Planning; `FB-backlog-draft-premises-unverified` in this bundle's `feedback/` was observed by the
Planning run and stays open for Backlog.
