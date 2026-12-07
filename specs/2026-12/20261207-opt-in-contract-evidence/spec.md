---
id: SPEC-opt-in-contract-evidence
title: Make contract evidence opt-in and retire inline review rule markers
summary: Replace computed rule status tokens with linked/unlinked link-presence tokens, keep devkit-contract autoloaded while non-blocking by default, retire inline review rule markers and mandatory coverage audits, and fix drift-reconciliation guidance.
status: in-progress
created: 2026-12-07
decomposed_from: PROP-living-spec-status-simplification
related_capabilities: [CAP-DOCS-contract-evidence, CAP-DOCS-document-model, CAP-GOV-spec-rules, CAP-DLV-delivery-workflows, CAP-DLV-drift-reconciliation, CAP-HARN-agent-guidance]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-opt-in-contract-evidence] Make contract evidence opt-in and retire inline review rule markers

## 1. Problem Statement & Motivation

Handed off from the accepted proposal on 2026-12-07; the decisions are `ADR-opt-in-contract-links` and
`ADR-warning-contract-validation`.

- **Preserved Materials**: `docs/materials/2026-12/20261207-opt-in-contract-evidence`
- **Target Docs Blueprint**: `PROP-opt-in-contract-evidence-target` (Living Spec targets for this plan and
  `reconcile.md`)

Inspection of the repository at the Planning head (`docs/materials/2026-12/20261207-opt-in-contract-evidence/options.md`) shows heavy annotation and enforcement
overhead for rule-level contract traceability:

- 62 active capabilities in 18 areas hold 730 rules: `implemented: 593` (561 with pytest tests only, 31 with viewer
  Vitest tests only, 1 with both), `review: 137`, `unverified: 0`, `planned: 0`, `partial: 0`. The repository carries
  958 `@pytest.mark.contract` decorators, 2,201 test links across both evidence sources and 137 `[review]` markers.
- `pytest --collect-only` reporting `implemented` overstates semantic verification: collection proves that a counted
  test names a rule, not that it ran or verifies the rule.
- The always-on `devkit-contract` `pytest11` plugin fails collection of any module with an invalid or unresolved
  marker, so a rule rename stops unrelated runs (consumer suites, `build-verify` worktrees), and `devkit docs evidence`
  fails entirely with `EVIDENCE_COLLECTION_FAILED` on one stale marker (historical Git `6de14b893940520a3dfece9c3917b440b549f372:docs/proposals/PROP-opt-in-contract-evidence/envelopes/scout-01.yaml`).
- `spec-sync` must add a test, a `[review]` marker or a written reason for each delivered rule, `reconcile-reviewer`
  reports a missing one as P2, and `spec-review` audits each added marker's assertions, even where traceability adds
  friction rather than value.
- `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/drift-reconciliation.md`
  (`CAP-DLV-drift-reconciliation`) records every rule without a collected test, `[planned]` rules included, as a
  coverage gap, while the delivery roles treat the same rule as a required action.

**Hypothesis**: Replacing `implemented`/`unverified` with `linked`/`unlinked` link-presence status tokens (avoiding
collision with the orthogonal `covered`/`uncovered` raw test-count fields), keeping `devkit-contract` autoloaded for
`@pytest.mark.contract` registration while turning validation into warnings unless strict validation is requested,
retiring `[review]` markers and mandatory coverage audits, and repositioning `@pytest.mark.contract` as an opt-in link
for high-value invariants will sharply reduce annotation and review friction while preserving `<CAP ID>#<slug>` rule
addressing and on-demand CLI inspection.

## 2. User Stories

- **US-1**: As an agent reading rule evidence, I want a rule's status to say only whether a counted test links to it
  (`linked`/`unlinked`) and to see the counts per area in one report, so that I do not read a link as verification or
  run one `--area` call per area.
- **US-2**: As a developer whose test carries a stale or mistyped `contract` marker, I want a warning instead of a
  collection error, so that a rule rename never stops an unrelated test run or the evidence report, while strict
  validation stays available on request.
- **US-3**: As an implementer or reviewer delivering a capability change, I want no rule to need a `contract` test,
  a `[review]` marker or a written reason, so that reconcile and review spend no effort on mandatory traceability.
- **US-4**: As a maintainer running `drift-reconciliation`, I want a rule without a counted test read as neither a
  mismatch nor a coverage gap, so that the playbook and the delivery roles agree.

## 3. Non-Goals

1. **Scope Excluded**: removing `<CAP ID>#<slug>` rule IDs (`RULE-capability-rule-ids`) or
   `RULE-document-reference`, or running test suites during `devkit docs evidence` collection.
2. **Scope Excluded**: evidence-source scope routing, Vitest tag CI, or degrading an evidence source's invalid keys
   to `EVIDENCE_MARKER_INVALID` (`PROP-external-evidence-source-scoping`); a source's invalid keys keep failing with
   `EVIDENCE_SOURCE_FAILED`, and devkit reads no `invalid` list from a source.
3. **Scope Excluded**: decoupling `[planned]` markers from work IDs (`PROP-decouple-planned-rule-markers`) and the
   `status: planned` capability inheritance (`PROP-living-spec-status-unification`); bare `[planned: <ID>]` and
   `[partial]` stay the inline progress markers.
4. **Scope Excluded**: a strict opt-in for this repository, or changes to any `pyproject.toml`, CI workflow or
   `docs/development/ci-cd.md` (`ADR-warning-contract-validation` clause 8).
5. **Scope Excluded**: deleting ADRs, rewriting historical `specs/`, or changing how `devkit rules test` runs managed
   rule tests (`FB-managed-rule-tests-carry-devkit-rule-ids` stays open).

## 4. Acceptance Criteria & Behavioral Contracts

The fixture project has capability CAP-A-x (area `alpha`) with rules First (one counted `contract` test), Second (no
test) and Third (marked `[partial]`), and capability CAP-B-y (area `beta`) with rule Only (no test) and rule Later
(marked `[planned: SPEC-b]`).

### [AC-01] Link-presence status in reports

- **Given** the fixture project
- **When** an agent runs `devkit docs evidence -n 0` and `devkit docs evidence -n 0 --format json`
- **Then** the exit code is `0`; CAP-A-x#first reports `status=linked`, CAP-A-x#second and CAP-B-y#only
  `status=unlinked`, CAP-A-x#third `status=partial` and CAP-B-y#later `status=planned`; the summary line reads
  `[EVIDENCE_SUMMARY: rules=5 covered=1 uncovered=4 linked=1 unlinked=2 planned=1 partial=1 collected=<n>
  head=<commit>]`; and JSON `summary.statuses` has exactly the keys `linked`, `unlinked`, `planned` and `partial`

### [AC-02] Status selection and retired status values

- **Given** the fixture project
- **When** an agent runs `devkit docs evidence --status unlinked -n 1`, then `devkit docs evidence --status
  implemented`, `--status unverified` and `--status review`
- **Then** the first run reports one rule with `[PAGE: total=2 offset=0 limit=1 count=1 next=1]` and a summary of
  `rules=2`; each retired value exits `2` with `ARGUMENT_INVALID` before any collection, its `[FIX]` naming `linked`,
  `unlinked` or that `review` is retired respectively

### [AC-03] Area summary

- **Given** the fixture project
- **When** an agent runs `devkit docs evidence -n 1` and `devkit docs evidence -n 1 --format json`
- **Then** the text output prints `[EVIDENCE_AREA: alpha rules=3 linked=1 unlinked=1 planned=0 partial=1]` and
  `[EVIDENCE_AREA: beta rules=2 linked=0 unlinked=1 planned=1 partial=0]` in that order right before
  `[EVIDENCE_SUMMARY: ...]`, counting the whole selection, not the page; JSON `summary.areas` is the list of the same
  two objects `{area, rules, statuses}`; a capability without `area` is counted first as `-` in text and `""` in
  JSON; an empty selection prints no area line and an empty `summary.areas`

### [AC-04] Rule lookup without the review notice

- **Given** the fixture project
- **When** an agent runs `devkit docs show CAP-A-x#first CAP-A-x#second --format json`
- **Then** the exit code is `0`, the rules report `status` `linked` and `unlinked`, and `notices` holds no
  `RULE_REVIEW_TESTED`; when the collection fails, the lookup shows only the status a `planned` or `partial` marker
  gives

### [AC-05] `[review]` is rule text

- **Given** a capability rule written `1. **Name**: [review] text` and a malformed `[review: x]` on another rule
- **When** the document is parsed, `devkit docs evidence` reports it and `devkit rules check --phase hygiene` runs
- **Then** both rules have `marker` null and compute `unlinked` without a test or `linked` with one; no
  `RULE_REVIEW_TESTED` or `SPEC_REVIEW_MALFORMED` is returned; and `devkit_docs.features.documents` exports no
  `REVIEW`

### [AC-06] Invalid marker warns and keeps the test

- **Given** a test module whose test carries `@pytest.mark.contract("CAP-A-x#first", "CAP-A-x#nope")` and a second
  test with `@pytest.mark.contract(1)`, in a project without strict validation
- **When** pytest runs the module
- **Then** both tests run and the session exits `0`; the warnings summary holds one
  `devkit_docs.adapters.pytest_plugin.ContractMarkerWarning` per bad argument reading `DOCS_RULE_UNRESOLVED
  <node ID> argument=CAP-A-x#nope: ...` and `CONTRACT_MARKER_INVALID <node ID> argument=1: ...`, each with its fix
  and the `-p no:devkit-contract` opt-out sentence

### [AC-07] Escalated warning is a module collection error

- **Given** the module of AC-06 under `filterwarnings = error` (or `-W error`)
- **When** pytest runs it
- **Then** the module fails collection with `devkit-contract: invalid contract markers in <module>` naming each code,
  node ID and argument; the session exits `2` serially, not `3`, and other modules still collect

### [AC-08] Project lookup warning

- **Given** two marked test modules whose pytest `rootpath` holds a nested `.devkit` directory below a Git top level
  without one (the project lookup fails with `DEVKIT_ROOT_NESTED`)
- **When** pytest runs them without strict validation and without `--contract-index`
- **Then** exactly one `ContractMarkerWarning` names `DEVKIT_ROOT_NESTED`, every test runs and the session exits
  `0`; under `filterwarnings = error` each of the two modules fails collection with that code

### [AC-09] Strict validation

- **Given** the module of AC-06
- **When** pytest runs it with `--contract-strict`, or with the ini option `contract_strict = true`
- **Then** the module fails collection in the 4.1 form and the session exits non-zero, as before this change; a
  failing project lookup with `--contract-index` fails collection whatever the strict setting

### [AC-10] Invalid arguments in the index

- **Given** the module of AC-06 under `filterwarnings = error`
- **When** pytest runs `--collect-only --contract-index PATH`
- **Then** the run exits `0` with no `ContractMarkerWarning`; the index lists the test under CAP-A-x#first and
  carries `invalid` with one `{node, argument, code, message}` item per bad argument in collection order (`[]` when
  there is none), and `version` stays `1`

### [AC-11] Invalid marker notice in the evidence report

- **Given** the fixture project with the module of AC-06
- **When** an agent runs `devkit docs evidence CAP-B-y`, then the same with `--strict`
- **Then** the report is produced with CAP-A-x#first still `linked` in a full run, and stderr holds one
  `EVIDENCE_MARKER_INVALID` warning per invalid item, whatever the selection, whose message names the argument and
  its code and whose `[TARGET]` is the node ID; the exit is `0`, and `1` under `--strict`; `devkit docs show` returns
  no such warning

### [AC-12] Repository markers stripped

- **Given** this repository after the change
- **When** an agent searches `docs/capabilities/` and runs `devkit docs evidence -n 0 --format json`
- **Then** no rule line opens its text with `[review]`, `summary.statuses` has no `review` key, and `unlinked`
  equals the stripped rules plus the rules that were unlinked before, give or take the rules this change adds or
  removes in `CAP-DOCS-contract-evidence`

### [AC-13] No mandatory contract-link obligation in guidance

- **Given** the `docs`, `spec` and `maintenance` bundle sources after the change
- **When** the guidance tests read `spec-sync`, `reconcile-reviewer`, `spec-review`, `capability-writing`, the
  capability template and `drift-reconciliation`
- **Then** none runs `devkit docs evidence --uncovered` as a required step, raises a finding for a rule without a
  counted test, audits a marker's assertions or teaches `[review]`; `capability-writing` says a test MAY name a rule
  with `@pytest.mark.contract` and no rule needs one; `drift-reconciliation` reads a rule without a counted test as
  neither a mismatch nor a coverage gap

### [AC-14] Living Spec and decision records agree

- **Given** the change's Living Spec edits
- **When** `devkit rules check` runs on the touched documents
- **Then** no violation is reported; `ADR-review-rule-status` is `status: superseded` with `superseded_by`, and
  `ADR-computed-rule-status`, `ADR-rule-show`, `ADR-contract-marker-plugin`, `ADR-collected-rule-evidence` and
  `ADR-capability-rule-ids` carry their reciprocal "Superseded in part by" lines

## 5. Assumptions

- The planned rules of `CAP-DOCS-contract-evidence` are the contract; the blueprint `PROP-opt-in-contract-evidence-target`
  lists the removals and renumbering applied at reconcile.
- The project lookup warning is issued on the first marked item, so pytest shows it with that item's location; its
  text reads `<CODE> <rootpath>: contract markers were not validated: <message>` with the fix and the opt-out
  sentence, since there is no argument to name.
- In the plugin's warning mode a form problem (no argument, a keyword, a non-string, a non-rule ID) found before a
  failing project lookup is not warned separately: **Project lookup warning** says no argument is validated.
- Under strict validation together with `--contract-index`, invalid arguments are collection errors, so the index of
  that run carries `invalid: []` for the surviving modules.
- Evidence sources: `EvidenceIndex.from_dict` accepts an optional `invalid` list, and the collection drops it for a
  source, keeping only the pytest run's list.
- A `rootpath` in no devkit project is no lookup failure: `find_project_root` falls back to the directory itself, which
  holds no capability, so every argument warns with `DOCS_ID_UNRESOLVED` (**Validation with warnings**).

## 6. Source feedback

None carried from the proposal; `FB-managed-rule-tests-carry-devkit-rule-ids` and
`FB-padr-whole-supersession-needs-partial-statement` stay open in `feedback/`.
