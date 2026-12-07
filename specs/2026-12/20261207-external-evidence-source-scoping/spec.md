---
id: SPEC-external-evidence-source-scoping
title: Add scope-aware graceful external evidence sources and Vitest tag CI
summary: Route external evidence sources by scope so irrelevant sources are skipped, degrade gracefully with structured advisories when a source is unavailable, and add CI verification for opt-in Vitest contract tags when present.
status: in-progress
created: 2026-12-07
depends_on:
  - SPEC-opt-in-contract-evidence
decomposed_from: PROP-living-spec-status-simplification
related_capabilities: [CAP-DOCS-contract-evidence, CAP-VIEW-repository-viewer]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-external-evidence-source-scoping] Add scope-aware graceful external evidence sources and Vitest tag CI

## 1. Problem Statement & Motivation

Handed off from the accepted proposal on 2026-12-07; the decisions are `ADR-scoped-evidence-sources`,
`ADR-unavailable-evidence-source`, `ADR-warning-source-keys` and `ADR-opt-in-vitest-contract-tags`.

- **Preserved Materials**: `docs/materials/2026-12/20261207-external-evidence-source-scoping`
- **Target Docs Blueprint**: `PROP-external-evidence-source-scoping-target` (Living Spec targets for this plan and
  `reconcile.md`)

Evidence sources declared under `[[tool.docs.evidence.sources]]` run on every `devkit docs evidence` and
`devkit docs show` call whatever the selection, and any failure of one stops the report with `EVIDENCE_SOURCE_FAILED`
(exit `2`). In this repository the only source, `viewer`, writes keys of `CAP-VIEW-repository-viewer` alone, yet a
host without Node or `packages/devkit-viewer/frontend/node_modules` gets no report for `--area documents` either, and a
new worktree must run `npm ci` (`just init && just viewer install`) before its first evidence call. A declared Vitest
tag naming a renamed rule passes `vitest run` and every CI job; only a local evidence call fails on it, and that fails
the whole report while a stale pytest marker only warns (`SPEC-opt-in-contract-evidence`).

**Hypothesis**: scoping a source by the capabilities its tests name, reporting a source whose toolchain is missing as
unavailable with a warning and statuses that are right or absent, dropping an invalid source key with the warning a
stale pytest marker gets, and running a strict evidence report in the CI `viewer` job make evidence collection
reliable on every host while a stale tag still fails CI.

## 2. User Stories

- **US-1**: As an agent reading the evidence of a Python-only capability, I want sources that cannot hold its evidence
  skipped, so that a report or lookup never needs a toolchain irrelevant to it.
- **US-2**: As an agent on a host without a source's toolchain, I want the report with what could be collected, a
  warning naming the missing source and no status that depends on it, so that I can work without guessing whether a
  rule is untested.
- **US-3**: As a developer who renamed a rule, I want a stale frontend tag to warn like a stale pytest marker locally
  and to fail CI, so that one tag never blocks every report and never drifts silently.
- **US-4**: As a maintainer of this repository, I want a new worktree to need only `just init`, so that Node is needed
  only for frontend work.

## 3. Non-Goals

1. **Scope Excluded**: executing test suites during collection or storing test results in the repository.
2. **Scope Excluded**: redesigning the `devkit-viewer` UI or renaming computed status tokens.
3. **Scope Excluded**: deleting ADRs under `docs/decisions/` or rewriting historical `specs/`.
4. **Scope Excluded**: an `areas`, `namespaces` or `--source` selection of sources, a Node-side rule-ID parser or Node
   in the `workspace` CI job (`ADR-scoped-evidence-sources`, `ADR-opt-in-vitest-contract-tags`).
5. **Scope Excluded**: checking the Node version against `engines` in `scripts/viewer.sh` (challenger finding 8 of
   Planning, waived).
6. **Scope Excluded**: the document arguments and active-work items of `devkit docs show` (`CAP-DOCS-contract-evidence`
   section 3.5 rules 9 to 13), which SPEC-active-work-cli-overlay (developed in parallel) owns.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] A source declares its capabilities
- **Given** a `[[tool.docs.evidence.sources]]` entry with `capabilities` holding capability IDs or aliases
- **When** `devkit docs evidence` or `devkit docs show <rule ID>` runs
- **Then** each alias counts as its canonical ID, and an entry whose `capabilities` is empty, not an array of strings,
  holds a repeated ID, an ID that does not resolve or one naming a document that is not a capability fails with
  `DOCS_CONFIG_INVALID` naming the value, exit `2`, before any collection runs.

### [AC-02] A scoped source runs only for its capabilities
- **Given** a source scoped to CAP-B-y and an unscoped source
- **When** `devkit docs evidence` naming CAP-A-x, `devkit docs evidence --area <text of CAP-A-x>` or
  `devkit docs show` on rule First of CAP-A-x runs
- **Then** the scoped source does not run and the unscoped one runs, exit `0`; with a selection after `ID` arguments
  and `--area` holding CAP-B-y (or a rule argument of CAP-B-y for `show`) both run, and `--uncovered` and
  `--status` never change which sources run.

### [AC-03] An out-of-scope key never counts
- **Given** a source scoped to CAP-A-x that writes a resolvable key of CAP-B-y
- **When** `devkit docs evidence` runs
- **Then** the key counts for no rule, one warning `EVIDENCE_MARKER_INVALID` names the source, the key and the code
  `EVIDENCE_SOURCE_OUT_OF_SCOPE` with the key's first node as `[TARGET]`, and the report exits `0` (`1` under
  `--strict`).

### [AC-04] An invalid source key warns instead of failing
- **Given** a source whose index holds a key that is not a rule ID, one that does not resolve, and an `invalid` item
- **When** `devkit docs evidence` runs
- **Then** none of them counts, one `EVIDENCE_MARKER_INVALID` per key and per item names the source, the key and its
  code (`CONTRACT_MARKER_INVALID`, `DOCS_ID_UNRESOLVED`, `DOCS_RULE_UNRESOLVED` or the item's code) with the first node
  as `[TARGET]`, the report is produced with the valid keys' tests and exits `0` (`1` under `--strict`), no
  `EVIDENCE_SOURCE_FAILED` is raised, and `devkit docs show` returns no such warning.

### [AC-05] An unavailable source degrades the report
- **Given** a source that exits `69` (after writing an index or not), or whose bare command name is not on `PATH`
- **When** `devkit docs evidence` runs
- **Then** the report is produced without that source's tests and with one warning `EVIDENCE_SOURCE_UNAVAILABLE`
  naming the source and its `capabilities` (or every capability), carrying the last 40 lines of its output and the
  source's `setup` as `[FIX]` when declared; it exits `0`, `1` under `--strict`.

### [AC-06] Rules of an unavailable source's scope are uncollected
- **Given** an unavailable source scoped to CAP-A-x whose rules include one with a counted pytest test, one with a
  `planned` or `partial` marker and one with neither
- **When** `devkit docs evidence` runs
- **Then** the first two keep their computed status, the third prints `status=-` (`"status": null` in JSON), matches
  no `--status` value, is neither `covered` nor `uncovered` nor kept by `--uncovered`, and `[EVIDENCE_SUMMARY: ...]`
  carries `uncollected=1` after the status counts (`"uncollected": 1` in the JSON `summary`), so the status counts and
  `uncollected` add up to `rules`; without an unavailable source it carries `uncollected=0`.

### [AC-07] A lookup keeps the collected evidence of an unavailable source
- **Given** an unavailable source scoped to the capability of a shown rule
- **When** `devkit docs show <rule ID>` runs
- **Then** the lookup lists the pytest tests and the other sources' tests, gives the status of AC-06, returns
  `EVIDENCE_SOURCE_UNAVAILABLE` and no `RULE_EVIDENCE_UNCOLLECTED`, and exits `0` (`1` under `--strict`).

### [AC-08] A broken source still fails
- **Given** a source that exits non-zero other than `69`, a path-like command that cannot start, or a source that
  exits `0` with no index or a malformed one
- **When** `devkit docs evidence` runs
- **Then** it fails with `EVIDENCE_SOURCE_FAILED`, exit `2`, naming the source with the last 40 lines of its output
  (or the start error) and its `setup` as `[FIX]` when declared; `devkit docs show` prints the lookup without
  collection with `RULE_EVIDENCE_UNCOLLECTED`, exit `0`.

### [AC-09] The viewer source reports itself unavailable
- **Given** a checkout where `node` is not on `PATH` or `packages/devkit-viewer/frontend/node_modules` is missing
- **When** `scripts/viewer.sh contract-index` runs with `DEVKIT_CONTRACT_INDEX` set
- **Then** it exits `69` with an error naming the missing piece and `just viewer install` and writes no index, while
  `lint`, `check`, `test` and `build` without `node_modules` keep exit `2`.

### [AC-10] The repository scopes its source and checks tags in CI
- **Given** this repository's configuration and CI workflow
- **When** they are read
- **Then** the `viewer` source declares `capabilities = ["CAP-VIEW-repository-viewer"]`, the `[worktree]` setup is
  `just init`, the CI `viewer` job runs `just init` and, after `just viewer install`, `devkit docs evidence --strict`
  over its default selection, `devkit docs evidence --strict` exits `0` in a checkout with the frontend dependencies,
  and the Living Spec makes frontend contract tags optional.

### [AC-11] The config template and guides describe the scope and the unavailable case
- **Given** `devkit config template`, `packages/devkit-docs/README.md`, `guides/INSTALL_GUIDE.md`,
  `docs/development/ci-cd.md` and `docs/development/reference/viewer.md`
- **When** they are read
- **Then** the template's source example carries a `capabilities` key with its help, and each guide that describes
  evidence sources names `capabilities`, exit `69` with `EVIDENCE_SOURCE_UNAVAILABLE`, the `EVIDENCE_MARKER_INVALID`
  warning of an invalid key and `EVIDENCE_SOURCE_FAILED` for every other failure.

## 5. Assumptions

1. The PATH check of AC-05 uses the `PATH` of the process running devkit, the one the source inherits; a bare name
   found there that still cannot start is broken (AC-08).
2. `EVIDENCE_SOURCE_OUT_OF_SCOPE` is a per-key code inside the `EVIDENCE_MARKER_INVALID` warning, as
   `CONTRACT_MARKER_INVALID` and the resolution codes are, and gets no advisory class or row of its own.
3. `[EVIDENCE_AREA: ...]` lines and `summary.areas` keep their keys: an area's `rules` counts its uncollected rules and
   its status counts do not; only the summary carries `uncollected` (blueprint section 4.3).
4. A selection with no capability (an `--area` matching none) runs only the unscoped sources.
5. The pytest `invalid` items are warned before the source keys, and source keys in source declaration order, each
   source's keys before its `invalid` items.
6. `CAP-DLV-delivery-workflows`, the `spec-sync` skill, the `reconcile-reviewer` role and their guidance test no
   longer name `EVIDENCE_SOURCE_FAILED` at the handoff base, so the conditional boundary for them and
   `.devkit/installation.json` is not used.
