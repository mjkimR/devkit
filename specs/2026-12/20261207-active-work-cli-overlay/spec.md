---
id: SPEC-active-work-cli-overlay
title: Compute active proposal and spec overlays in devkit docs lookup
summary: Compute and display a 1:N overlay of active proposal and spec work targeting capability and Living Spec document IDs on demand in devkit docs show and browse commands without editing shared capability files.
status: in-progress
created: 2026-12-07
depends_on:
  - SPEC-opt-in-contract-evidence
decomposed_from: PROP-living-spec-status-simplification
related_capabilities: [CAP-DOCS-document-lookup, CAP-DOCS-contract-evidence, CAP-DLV-proposal-planning, CAP-DLV-spec-bundles]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-active-work-cli-overlay] Compute active proposal and spec overlays in devkit docs lookup

## 1. Problem Statement & Motivation

Handed off from the accepted proposal on 2026-12-07; the decision is `ADR-active-work-overlay`.

- **Preserved Materials**: `docs/materials/2026-12/20261207-active-work-cli-overlay`
- **Target Docs Blueprint**: `PROP-active-work-cli-overlay-target` (Living Spec targets for this plan and
  `reconcile.md`)

Today the only record of which proposal or spec is changing a capability is the work ID inside its
`[planned: <PROP or SPEC ID>]` marker in the shared capability file. Concurrent Planning on one area edits the same
files, handoff rewrites the IDs, and `PROP-decouple-planned-rule-markers` can drop the work ID only once the same fact
is available another way. That fact lives where `main` cannot see it: a `reviewing` proposal's `target-docs.md` exists
on its `plan-<slug>` branch and an open spec unit only on its `dev-<slug>` branch. `devkit docs show <CAP ID>` refuses
a capability ID with `ARGUMENT_INVALID`, and no command lists the documents under change.

**Hypothesis**: a document-level 1:N overlay of active proposals and specs, computed on demand by a devkit-spec
provider behind a workflow-neutral `devkit.docs.active_work` entry-point group and shown by `devkit docs show` and
`devkit docs list --active-work`, gives agents accurate active-work visibility in text and JSON without writing shared
capability files and without any devkit-docs dependency on devkit-spec. Matching uses only declared targets and exact
document files of `boundaries.owns`, never body references or directory prefixes
(`docs/materials/2026-12/20261207-active-work-cli-overlay/discovery-evidence.md`).

## 2. User Stories

- **US-1**: As an agent about to change a capability, I want `devkit docs show <CAP ID>` to list every proposal and
  spec currently targeting it, including work on `plan-*` and `dev-*` branches, so that I see concurrent work before I
  edit the shared file.
- **US-2**: As an agent reading one rule, I want `devkit docs show <CAP ID>#<slug>` to add its capability's active work
  beside the rule's own marker, so that the overlay works whether or not the marker still carries a work ID.
- **US-3**: As a Host planning parallel work, I want `devkit docs list --active-work` to list only the documents under
  change with their work IDs, so that I find overlaps in one call while the default `list` stays as cheap as before.

## 3. Non-Goals

1. **Scope Excluded**: any package dependency or import from devkit-docs on devkit-spec; devkit-docs computes nothing
   without a provider.
2. **Scope Excluded**: removing work IDs from `[planned]` markers, `Replaces **<old>**.` rewrites,
   `spec-planned-rules`, handoff rewrites or `settle-conflicts` (`PROP-decouple-planned-rule-markers`).
3. **Scope Excluded**: storing overlay state in `docs/`, writing a file or Git ref during lookup, fetching, or reading
   remote-tracking refs or another worktree's uncommitted files.
4. **Scope Excluded**: evidence source scoping, unavailable-source degradation and source key warnings
   (`PROP-external-evidence-source-scoping`, developed in parallel).
5. **Scope Excluded**: deleting ADRs or rewriting historical `specs/`.

## 4. Acceptance Criteria & Behavioral Contracts

Fixtures: a project with capability CAP-A-x (rules First and Second, Second marked `[planned: SPEC-b]`), capability
CAP-A-y, decision ADR-d and a spec bundle; a stub provider registered in `devkit.docs.active_work` unless stated.

### [AC-01] Document lookup with active work

- **Given** a provider reporting SPEC-b (kind `spec`, status `in-progress`, ref `dev-b`, path of CAP-A-x via
  `reconcile`)
- **When** an agent runs `devkit docs show CAP-A-x` and the same with `--format json`
- **Then** the exit code is `0`, no evidence collection runs, and stdout is exactly
  `[DOCUMENT_SHOW: CAP-A-x kind=capability status=active path=<path> title=X]`,
  `[ACTIVE_WORK: CAP-A-x work=SPEC-b kind=spec status=in-progress ref=dev-b via=reconcile]` and
  `[RULE_SHOW: rules=0 documents=1 collected=- head=<commit|->]`; the JSON object has the keys `head`, `collected`
  (`null`), `rules` (`[]`), `documents` (one `{id, kind, status, path, title, alias}`), `active_work`
  (`{"CAP-A-x": [{"id": "SPEC-b", "kind": "spec", "status": "in-progress", "ref": "dev-b", "via": "reconcile"}]}`)
  and `notices`

### [AC-02] Rule lookup carries its capability's active work

- **Given** the provider of AC-01
- **When** an agent runs `devkit docs show CAP-A-x#first CAP-A-x#second CAP-A-x`
- **Then** exactly one collection runs, the output holds one `[ACTIVE_WORK: CAP-A-x ...]` line whatever the number of
  rules and document arguments naming CAP-A-x, the summary reads `rules=2 documents=1`, and CAP-A-x#second keeps
  `marker=planned work=SPEC-b` from its marker; with a provider reporting no item, the rule lines are unchanged and no
  `[ACTIVE_WORK: ...]` line is printed

### [AC-03] Argument kinds and errors

- **Given** the fixture project
- **When** an agent runs `devkit docs show ADR-d` (a decision), `devkit docs show <spec ID>`, and
  `devkit docs show CAP-A-x CAP-NOPE-z`
- **Then** the decision is looked up (exit `0`); the spec ID exits `2` with `ARGUMENT_INVALID` naming its kind; the
  last exits `2` reporting `DOCS_ID_UNRESOLVED` for CAP-NOPE-z; no collection runs and no provider is called on an
  argument error; an alias argument prints `alias=<alias>`, and repeated arguments are shown once

### [AC-04] Exact document matching

- **Given** one provider whose items list `docs/capabilities/a/` (a directory), a path no indexed document has, a path
  with a `#first` fragment, and two items SPEC-b (ref `dev-b`) and PROP-c (ref none) on CAP-A-x; and a second
  provider, loaded later, reporting SPEC-b again on CAP-A-x with another status
- **When** an agent runs `devkit docs show CAP-A-x CAP-A-y --format json`
- **Then** `active_work["CAP-A-x"]` is PROP-c then SPEC-b, SPEC-b carrying the first provider's status, and
  `active_work["CAP-A-y"]` is `[]`

### [AC-05] Provider failure, skipped sources and no provider

- **Given** a provider that raises, one that returns a malformed result, and one that reports skipped sources
  `dev-q: budget exceeded`
- **When** an agent runs `devkit docs show CAP-A-x`, then the same with `--strict`, then with no provider registered
- **Then** each failing provider adds one `DOCS_OVERLAY_FAILED` warning with `[TARGET] extension: <name>` and the other
  provider's items are still shown; the skipping provider adds one `DOCS_ACTIVE_WORK_PARTIAL` notice whose `[DETAIL]`
  lists `dev-q: budget exceeded`; the exit is `0`, and `1` under `--strict` only because of the warnings (a notice
  alone keeps `0`); without a provider no `[ACTIVE_WORK: ...]` line and no notice appears

### [AC-06] `list --active-work`

- **Given** the provider of AC-04
- **When** an agent runs `devkit docs list capability --active-work -n 1`, the same with `--format json`, and plain
  `devkit docs list`, `resolve`, `refs` and `search` commands
- **Then** only CAP-A-x is listed (`[PAGE: total=1 ...]`), its line carries `active_work=PROP-c,SPEC-b` after the
  overlay fields, its JSON record carries `active_work` as the item list; `[NEXT_CMD: ...]` and `[HISTORY_CMD: ...]`
  repeat `--active-work`; the other commands call no provider and their output carries no `active_work`

### [AC-07] devkit-spec provider sources

- **Given** a Git repository whose checkout (on `main`) holds an accepted proposal PROP-a (targets CAP-A-x and a
  `waived` target; `boundaries.owns` lists CAP-A-y's file, `docs/capabilities/` and a code file), a draft proposal
  PROP-d whose local `plan-d` branch holds it as `reviewing`, a spec bundle of slug `c` on a local `dev-c` branch with
  `reconcile.md` targets, a spec of slug `g` on `dev-g` with only `target-docs.md`, and a remote-tracking
  `refs/remotes/origin/plan-r` holding a reviewing proposal
- **When** the registered devkit-spec provider runs
- **Then** it reports PROP-a (ref none) with CAP-A-x `via=targets` and CAP-A-y `via=owns`, PROP-d (`reviewing`, ref
  `plan-d`), SPEC-c (ref `dev-c`, `via=reconcile`) and SPEC-g (`via=targets`), and nothing for `plan-r` or for the
  waived target, the directory or the code file

### [AC-08] One item per work

- **Given** slug `e` with a local `plan-e` (proposal accepted) and `dev-e` (spec planned), a completed spec of slug `f`
  in the checkout and a local `plan-f` holding an accepted PROP-f, and the checkout itself on `dev-c` with an
  uncommitted `reconcile.md` target change
- **When** the provider runs
- **Then** it reports SPEC-e only, no PROP-f, and SPEC-c once with ref none and the checkout's uncommitted targets

### [AC-09] Bounded discovery

- **Given** a `dev-h` branch whose slug names two spec bundles, a `dev-z` branch with no unit, and a discovery budget
  that has run out before the remaining branches
- **When** the provider runs, and then runs on a workspace outside Git
- **Then** `dev-h` and every unread branch are reported as skipped with their reasons, `dev-z` is not, the work of the
  other sources is still reported; outside Git the checkout's work is reported with no skipped source

### [AC-10] Read-only lookup

- **Given** the repository of AC-07
- **When** `devkit docs show CAP-A-x` and `devkit docs list --active-work` run
- **Then** `git for-each-ref`, `git status --porcelain` and the files under the repository are unchanged

### [AC-11] Living Spec and architecture agree

- **Given** the change's Living Spec edits
- **When** `devkit rules check` runs on the unit and the touched documents
- **Then** no violation is reported; the rules this spec implements carry no `[planned: SPEC-active-work-cli-overlay]`
  marker, **Rule arguments only** and **One collection per call** are replaced under their names, and no devkit-docs
  module imports devkit-spec (`RULE-architecture`)

## 5. Assumptions

- The planned rules (`CAP-DOCS-document-lookup` section 3.7, `CAP-DOCS-contract-evidence` section 3.5 rules 9-13,
  `CAP-DLV-proposal-planning` rules 18-21, `CAP-DLV-spec-bundles` rule 10) are the contract;
  `PROP-active-work-cli-overlay-target` lists the non-rule edits. Their wording already sits on the landed
  `SPEC-opt-in-contract-evidence` text, so no rebase of substance is needed.
- A provider returns a plain mapping `{"items": [{"id", "kind", "status", "ref", "paths": [{"path", "via"}]}],
  "skipped": [{"source", "reason"}]}`; any other shape is malformed. Plain data keeps the group workflow-neutral.
- `DOCS_ACTIVE_WORK_PARTIAL` is added once per provider that reported skipped sources (rule 5 reads per provider).
- `show` prints rule result lines, then `[DOCUMENT_SHOW: ...]` lines, then `[ACTIVE_WORK: ...]` lines grouped by
  document in first-argument order (a rule counting as its capability), then the summary and the rule texts. JSON
  `active_work` holds a key for every document shown or named through a rule, `[]` when it has no item; `head` is the
  workspace commit also for a document-only call.
- The provider takes a `boundaries.owns` entry as a file when it does not end with `/`, starts with `docs/` and is no
  directory at that source; docs-root-relative entries are not matched.
- A proposal or spec whose declarations cannot be read is a skipped source (the branch, or the unit directory in the
  checkout) with the reason; the unit then falls back to the next source of its slug.
- A reused slug in the checkout (several units of one kind) gives its one active unit; several active units are a
  skipped source `checkout` with an ambiguous reason, as a branch with several units is (review finding, stated in
  `CAP-DLV-proposal-planning` rule 21). A status overlay may not set `active_work`, a field `list` reserves.
- The provider's module is `devkit_spec.features.scope.services.active_work`; its entry point is
  `spec = devkit_spec.features.scope.services.active_work:active_work`.

## 6. Source feedback

None carried from the proposal.
