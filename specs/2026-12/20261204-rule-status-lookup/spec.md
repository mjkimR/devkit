---
id: SPEC-rule-status-lookup
title: Computed rule status from contract markers, rule lookup and per-area status report
summary: Computes rule status from collected contract markers and in-text markers with no stored state, and adds a rule lookup and a per-area JSON status report generated at HEAD.
status: in-progress
created: 2026-12-04
depends_on:
  - SPEC-contract-test-marker
  - SPEC-planned-rule-markers
decomposed_from: PROP-capability-contract-status
related_capabilities:
  - CAP-DOCS-contract-evidence
  - CAP-DOCS-document-lookup
  - CAP-TRACE-code-entrypoints
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-rule-status-lookup] Computed rule status from contract markers, rule lookup and per-area status report

## 1. Problem Statement & Motivation

Handed off from proposal PROP-rule-status-lookup on 2026-12-04.
- **Preserved Materials**: `docs/materials/2026-12/20261204-rule-status-lookup`
- Target Docs Blueprint: `PROP-rule-status-lookup-target` (Living Spec targets for this plan and reconcile.md)

### 1.1 Background & Hypothesis

This proposal is decomposed from the draft ~~PROP-capability-contract-status~~ (size XL, last present at 18da2c8dd).
With rule IDs, `contract` marker tests (`SPEC-contract-test-marker`) and in-text `[planned: <ID>]` and `[partial]`
markers (`SPEC-planned-rule-markers`) in place, an agent still assembles a rule's status, decisions, code and
evidence by hand from `devkit docs resolve`, `devkit docs refs --direction out`, the capability's `entrypoints` and
`devkit docs evidence`, and no command reports the status of an area.

Hypothesis (inherited): when status is computed from the collected marker tests and the visible in-text marker,
agents read one answer per rule and evidence gaps become measurable per area.

### 1.2 Decisions

`ADR-computed-rule-status` fixes the status values, their precedence (`planned` > `partial` > `implemented` >
`unverified`, counts kept beside), the owner (`devkit_docs.features.evidence`), one collection per call with no cache,
and the per-area report as an extension of `devkit docs evidence`. `ADR-rule-show` fixes `devkit docs show`, its
argument handling, the degraded lookup with `RULE_EVIDENCE_UNCOLLECTED` (user decision q2), the opt-in per-rule
`Entrypoints:` line with `RULE_ENTRYPOINT_INVALID` (user decision q1), its text and JSON output and exit codes.
`PROP-rule-status-lookup-target` holds the Living Spec and guidance text. This spec implements them as accepted; the
one new feature edge, `evidence` → `devkit_docs.features.governance`, is accepted by the user and declared here.

### 1.3 Premise check against the base

At the handoff base 96da3f0d8 `SPEC-contract-test-marker` and `SPEC-planned-rule-markers` are completed: the rule
record carries `marker`, `work` and `malformed`, and `CollectEvidenceUseCase` returns the collected index. The draft
`SPEC-contract-evidence-docs` the proposal names is completed too, so the narrowed test ownership no longer overlaps
any open spec. No capability rule carries an `Entrypoints:` line yet. Both differences are inside the agreed scope
(assumptions).

Assumptions taken where the decisions leave a detail open:

- On argument errors `devkit docs show --format json` prints `{"errors", "notices"}`, as `devkit docs resolve` does
  for its errors, instead of the lookup object; the text form renders each error on stderr.
- A rule may hold more than one `Entrypoints:` line; each is read. An item of the line that is not a code span is
  invalid and reported with `RULE_ENTRYPOINT_INVALID` like a path that breaks the contract.
- Document-level entrypoints are listed as written in the frontmatter, without the existence check
  `RULE-code-entrypoints` already performs.

## 2. User Stories

- **US-1**: As an agent about to change a rule, I want `devkit docs show <CAP ID>#<slug>` to print its computed
  status, the decisions it cites, where it is built, the tests that verify it and its text, so that one call replaces
  four lookups.
- **US-2**: As a maintainer, I want `devkit docs evidence --area <text> --limit 0 --format json` to carry each rule's
  status and per-status counts, so that the evidence state of an area is measurable at HEAD without a stored report.
- **US-3**: As a capability author, I want an optional per-rule `Entrypoints:` line, so that a rule can name the files
  that build it when the document-level `entrypoints` are too broad.

## 3. Non-Goals

1. **Scope Excluded**: hand-maintained status documents or status fields; storing status reports, test results,
   per-rule verification commits or a cache of the collection.
2. **Scope Excluded**: fetching, running or reading test results; status never depends on whether a test passes.
3. **Scope Excluded**: any blocking check for planned rules, rule status or rule entrypoints; no new `RULE-*` check
   (unresolved decision citations stay with `RULE-document-reference`).
4. **Scope Excluded**: rule status in `devkit docs resolve`, `refs` or `list`, rule-level paths in `devkit docs list
   --file` or `RULE-code-entrypoints`, and usecase-derived status in the viewer.

## 4. Acceptance Criteria & Behavioral Contracts

Example IDs below (CAP-S-z, ADR-a, PADR-b, PROP-x and the like) are fixtures, written as plain text.

### [AC-01] Status precedence

- **Given** rule records with marker `planned` (valid or malformed) and with marker `partial`, each with and without a
  counted test, and rules without a marker with one counted test, with only excluded tests and with no test
- **When** the status service computes their status
- **Then** it returns `planned` for each planned record, `partial` for each partial record, `implemented` for the
  counted test and `unverified` for the other two, and without a collection it returns the marker or nothing.

### [AC-02] `devkit docs evidence` reports status

- **Given** a workspace whose capability CAP-S-z has a rule marked `[planned: PROP-x]` with one counted test, a rule
  marked `[partial]` without tests, a rule with one counted test, a rule with only an excluded test and a rule with
  none, and a fake collection
- **When** `devkit docs evidence CAP-S-z` runs in text, `--area <its area> --limit 0 --format json` and `--uncovered`
- **Then** each `[RULE_EVIDENCE: ...]` line ends with `status=<status> marker=planned|partial|- work=<ID|->` after
  `conditional=`, `[EVIDENCE_SUMMARY: ...]` carries `implemented=1 unverified=2 planned=1 partial=1` after
  `uncovered=`, each JSON rule item has `status`, `marker` and `work`, the JSON summary has `statuses` with the same
  four counts, `covered` and `uncovered` keep their counted-test meaning (`covered=2 uncovered=3`, the partial rule
  listed by `--uncovered`), and the command exits `0`.

### [AC-03] `devkit docs show` prints the lookup

- **Given** a workspace whose rule CAP-S-z#planned cites ADR-a (accepted), PADR-b, an unresolved ADR ID, a superseded ADR-c and ADR-a again,
  carries `[planned: PROP-x]` naming an existing proposal, has an `Entrypoints:` line naming one existing file, and
  whose capability declares one document entrypoint, and a fake collection with one counted and one skipped test of
  the rule
- **When** `devkit docs show CAP-S-z#planned` runs
- **Then** it prints in order `[RULE_STATUS: CAP-S-z#planned status=planned marker=planned work=PROP-x
  work_status=accepted counted=1 excluded=1 conditional=0 document=CAP-S-z document_status=active path=... line=...
  name=Planned]`, one `[RULE_DECISION: ...]` each for ADR-a, PADR-b and ADR-c (`status=superseded`) in first-citation order (the unresolved one left
  out without a notice), `[RULE_ENTRYPOINT: ... source=rule]` then `[RULE_ENTRYPOINT: ... source=document]`, two
  `[EVIDENCE_TEST: ...]` lines in collection order, `[RULE_SHOW: rules=1 collected=<n> head=<commit|->]`, and last
  `[RULE_TEXT: CAP-S-z#planned lines=<n>]` followed by the rule's lines as written, nothing on stderr; exit `0`.

### [AC-04] `devkit docs show` JSON and repeated arguments

- **Given** the workspace of AC-03, where CAP-S-old is an alias of CAP-S-z
- **When** `devkit docs show CAP-S-old#covered CAP-S-z#covered CAP-S-z#bare --format json` runs
- **Then** stdout is one object with `head`, `collected`, `rules` and `notices`; `rules` holds two items in
  first-argument order, the first with `alias` set to the alias, every key of `ADR-rule-show` decision 9 present
  (list keys always, absent scalars `null`), and `text` the rule's lines; the collection ran once.

### [AC-05] Argument errors are all reported before any collection

- **Given** arguments naming an unresolved document, an unresolved rule, a capability ID without a rule and a
  non-capability document ID, next to one valid rule ID
- **When** `devkit docs show` runs with them
- **Then** it reports `DOCS_ID_UNRESOLVED`, `DOCS_RULE_UNRESOLVED` and `ARGUMENT_INVALID` twice (one per failing
  argument), runs no collection, prints no `RULE_STATUS` line and exits `2`.

### [AC-06] Degraded lookup when collection fails

- **Given** a planned rule, a partial rule and an unmarked rule, and a collection that raises
  `EVIDENCE_COLLECTION_FAILED`, `EVIDENCE_PLUGIN_DISABLED` or `EVIDENCE_COLLECTION_UNAVAILABLE`
- **When** `devkit docs show` runs for the three rules
- **Then** for each code it prints every lookup with `status=planned`, `status=partial` and `status=-`, `counted=-
  excluded=- conditional=-`, no `[EVIDENCE_TEST: ...]` line, `[RULE_SHOW: ... collected=- ...]`, the warning
  `RULE_EVIDENCE_UNCOLLECTED` whose message names the collection's code and whose `[ACTION]` carries that code's fix,
  and exits `0`, or `1` under `--strict`; JSON gives `status` `null` for the unmarked rule and `collected` `null`.

### [AC-07] Rule entrypoints

- **Given** rules whose `Entrypoints:` line names an existing file, a directory, a missing file, an absolute path
  and a glob, a rule without the line, and a rule whose lookalike `Entrypoints:` line sits in a fenced block
- **When** the entrypoint service reads each rule and `devkit docs show` prints them
- **Then** only the existing file is listed with `source=rule`, before the capability's frontmatter `entrypoints` with
  `source=document`; each of the directory, the missing file, the absolute path and the glob yields one
  `RULE_ENTRYPOINT_INVALID` warning naming the rule, its line and the path; the fenced lookalike and the rule without
  the line yield nothing; exit `0` (`1` under `--strict`).

### [AC-08] One collection per call end to end

- **Given** a fixture workspace with one capability and one marked test
- **When** `devkit docs show` runs for two rules of it and `devkit docs evidence` runs
- **Then** both commands exit `0` from a real `pytest --collect-only` run, `show` reports `status=implemented` for the
  marked rule and `status=unverified` for the other, and the evidence JSON summary carries `statuses`.

### [AC-09] Living Spec and guidance

- **Given** the targets of `PROP-rule-status-lookup-target`
- **When** the change lands
- **Then** `CAP-DOCS-contract-evidence`, `CAP-DOCS-document-lookup`, `CAP-TRACE-code-entrypoints`, the glossary,
  `ARCH-05-2-components`, the devkit-docs README, `capability-writing` and the docs bundle `AGENTS.md` carry the
  blueprint changes, `.devkit/architecture.toml` declares the edge `evidence` → `devkit_docs.features.governance`,
  `devkit sync --check` exits `0` and `devkit rules check --ci` reports no violation.
