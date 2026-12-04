---
id: SPEC-frontend-contract-evidence
title: Contract evidence from frontend tests
summary: Let rule evidence count frontend (Vitest) tests, so capability rules verified only by the viewer's frontend tests stop reporting unverified.
status: in-progress
created: 2026-12-04
related_capabilities: [CAP-DOCS-contract-evidence, CAP-DOCS-namespaces, CAP-VIEW-repository-viewer]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-frontend-contract-evidence] Contract evidence from frontend tests

## 1. Problem Statement & Motivation

Handed off from proposal PROP-frontend-contract-evidence on 2026-12-04.
- **Preserved Materials**: `docs/materials/2026-12/20261204-frontend-contract-evidence`
- Target Docs Blueprint: `PROP-frontend-contract-evidence-target` (Living Spec targets for this plan and reconcile.md)

`devkit docs evidence` counts only collected pytest items carrying the `contract` marker
(`CAP-DOCS-contract-evidence`). 27 of the 28 rules of sections 4.4 and 4.5 of `CAP-VIEW-repository-viewer` report
`unverified` although Vitest tests under `packages/devkit-viewer/frontend/src/` assert them, so the status
understates coverage for any capability whose verification lives in a non-Python suite.

This change lets a project declare evidence sources, commands that write the contract index format, which devkit
validates and merges with the pytest collection (`ADR-external-evidence-sources`); a source that cannot run fails
the report (`ADR-evidence-source-failure`); the viewer's Vitest suite is the first source, naming rules as strict
literal tags (`ADR-vitest-rule-tags`).

## 2. User Stories

- **US-1**: As an agent checking rule coverage, I want rules verified only by frontend tests to report
  `implemented`, so that `devkit docs evidence --uncovered` points at real gaps.
- **US-2**: As a consumer project maintainer, I want to declare another runner as an evidence source, so that its
  tests count without a devkit change per runner.
- **US-3**: As an agent, I want a source that cannot run to fail with one code and a setup fix, so that statuses
  never depend on which host ran the report.

## 3. Non-Goals

1. **Scope Excluded**: a built-in reader of any non-Python runner in devkit; the source's writer belongs to the
   project (`ADR-external-evidence-sources`).
2. **Scope Excluded**: a source timeout, a source selection option or a report that leaves a failing source out.
3. **Scope Excluded**: changes to the `devkit-contract` pytest plugin, the `contract` marker, the counting rules of
   `CAP-DOCS-contract-evidence` section 3.2 or the status rules of section 3.4.
4. **Scope Excluded**: tagging frontend tests for rules outside sections 4.4, 4.5 and 6.1 of
   `CAP-VIEW-repository-viewer`, and tagging a test that does not assert its rule's central obligation.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] A declared source's tests merge into the report
- **Given** a project with capability rules, one pytest `contract` test and a declared source whose command writes
  a valid index naming a rule with one counted and one excluded test
- **When** `devkit docs evidence <CAP ID>` and `devkit docs evidence <rule ID> --format json` run
- **Then** the command exits `0`; the rule's status is `implemented`; each `[EVIDENCE_TEST: ...]` line ends with
  `source=pytest` or `source=<name>` and each JSON `tests` item carries `"source"`; the pytest tests come first,
  then each source's sorted by node; `collected` is the sum of the pytest items and the source's `collected`.

### [AC-02] A malformed source entry fails before collection
- **Given** a `[[tool.docs.evidence.sources]]` entry with an unknown key, a missing or empty `command`, a
  duplicate name, the name `pytest`, or a `cwd` that is not an existing canonical workspace-relative directory
- **When** `devkit docs evidence` or `devkit docs show <rule ID>` runs
- **Then** it exits `2` with `DOCS_CONFIG_INVALID` naming the value and runs no collection, while
  `devkit docs list` still succeeds; an `evidence` table whose shape is broken (not a table, an unknown key, or
  `sources` not an array of tables) fails every `[tool.docs]` reader with `DOCS_CONFIG_INVALID`.

### [AC-03] A source that cannot run fails the report
- **Given** a declared source with `setup = "just viewer install"` whose command cannot start, exits other than
  `0`, writes no index, or writes an object that is not of the index format
- **When** `devkit docs evidence` runs
- **Then** it exits `2` with `EVIDENCE_SOURCE_FAILED` whose message names the source and carries at most the last 40
  lines of its output and whose `[FIX]` is `just viewer install`; without `setup` the `[FIX]` is a fixed default.

### [AC-04] Source rule IDs are validated and canonicalized
- **Given** a source index whose `rules` keys include a key that is not a rule ID and a key that does not resolve
- **When** `devkit docs evidence` runs
- **Then** it exits `2` with `EVIDENCE_SOURCE_FAILED` listing each failing key with its code
  (`CONTRACT_MARKER_INVALID` or `DOCS_RULE_UNRESOLVED`/`DOCS_ID_UNRESOLVED`) and its first node; a key written with
  a document alias counts under the canonical rule ID, and a test listed under two keys of one rule counts once.

### [AC-05] `show` degrades on a failing source
- **Given** a declared source that fails
- **When** `devkit docs show <rule ID>` runs
- **Then** it exits `0` (`1` under `--strict`), prints the lookup with null counts and no tests, and warns
  `RULE_EVIDENCE_UNCOLLECTED` naming `EVIDENCE_SOURCE_FAILED`.

### [AC-06] A source runs in isolation
- **Given** a declared source with `cwd`
- **When** the collection runs it
- **Then** its command runs without a shell from `cwd`, with `DEVKIT_CONTRACT_INDEX` naming a fresh file outside
  the workspace and `DEVKIT_WORKSPACE_ROOT` the absolute workspace root; its output is not forwarded; the temporary
  directory no longer exists after the command, on success and on failure.

### [AC-07] The viewer source writes its index from Vitest's collected tree
- **Given** frontend tests carrying rule-ID tags on a test or an enclosing `describe`, including a skipped, a todo
  and a `fails` test
- **When** `scripts/viewer.sh contract-index` runs with `DEVKIT_CONTRACT_INDEX` set
- **Then** it exits `0` without running a test body and writes an index whose `rules` keys are the `#` tags (own and
  inherited), with node `<path relative to DEVKIT_WORKSPACE_ROOT>::<full test name>`, `reason` `skip` for skip and
  todo, `xfail` for `fails`, `conditional` false; without `DEVKIT_CONTRACT_INDEX` it exits `2`.

### [AC-08] A focused or broken frontend file fails the viewer source
- **Given** a collected frontend test in `only` mode, or a test file that fails to collect (an undeclared tag
  included)
- **When** `scripts/viewer.sh contract-index` runs
- **Then** it exits non-zero naming the focused test or the failing file and writes no index.

### [AC-09] Rule-ID tags are declared and strict
- **Given** `frontend/vite.config.ts`
- **When** `just viewer test` runs
- **Then** every rule-ID tag the tests use is declared in `test.tags` with `strictTags` on, and the suite passes.

### [AC-10] Frontend-verified rules report implemented
- **Given** this repository with the `viewer` source declared and the tests tagged; the baseline with the source
  undeclared is `implemented=1 unverified=27 planned=4` for `CAP-VIEW-repository-viewer`
- **When** `uv run devkit docs evidence CAP-VIEW-repository-viewer --limit 0` runs
- **Then** it exits `0` with `planned=0`, and every rule a frontend test asserts reports `implemented`, the
  remainder `unverified` and listed in the final report.

### [AC-11] New worktrees can collect the viewer source
- **Given** `.devkit/config.toml`
- **When** a worktree is created
- **Then** `[worktree] setup` is `just init && just viewer install` and the source `viewer` is declared with
  `setup = "just viewer install"`.

### [AC-12] Guidance names the new collection code
- **Given** the `reconcile-reviewer` role and the `spec-sync` skill
- **When** an agent reads them
- **Then** both list `EVIDENCE_SOURCE_FAILED` among the collection codes that make it name the skipped check, and
  the `spec-sync` coverage fix names a test in its suite's form (a `contract` marker or a declared source's form).

## 5. Assumptions

- The Vitest CLI (`vitest list`) never calls reporter hooks, and Vitest's Node API `collect` with `staticParse:
  false` fires no `onTestModuleCollected` either (probed in this worktree on Vitest 5.0.5); the viewer's writer
  therefore reads the collected tree from the Node API, the fallback `ADR-vitest-rule-tags` decision 5 names.
- Vitest resolves `it.only` at collection into mode `run` with siblings `skip`; the writer detects focus from the
  module's `containsOnly` flag and names the tests in mode `run` of that module.
- Rule-ID tags with `#` and `-` pass Vitest's tag-name check (probed).

## 6. Carried Proposal Notes

### Proposed Design & Impact


Direction settled by the user in the question round (scope generic; an unrunnable source fails; Vitest rules as
strict literal tags), recorded in `decisions/` and written as planned rules in `CAP-DOCS-contract-evidence` and
`CAP-VIEW-repository-viewer` (`target-docs.md` lists the rest). Evidence: `docs/materials/2026-12/20261204-frontend-contract-evidence/vitest-evidence.md`.

#### Spike answers

- **Q1** (rule form in Vitest): native `tags` written as string literals on a test or an enclosing `describe`,
  declared in `test.tags` with `strictTags` on, so an undeclared tag fails its file in every `vitest run`. devkit
  rejects a key that is not a rule ID with `CONTRACT_MARKER_INVALID` and an unresolved one with the shared
  resolution's code when it merges the source (`ADR-vitest-rule-tags`). `vitest list --json` carries no tags and
  drops skipped tests, so it is not the channel.
- **Q2** (collection): devkit runs project-declared commands; the viewer's runs Vitest's runtime collection (no test
  body) with a custom reporter writing the contract index. It is not optional: a declared source that cannot run
  fails the report with `EVIDENCE_SOURCE_FAILED`, exit `2` (`ADR-evidence-source-failure`).
- **Q3** (scope): generic. Any project declares `[[tool.docs.evidence.sources]]`; each command writes the
  `--contract-index` format; the viewer is the first adopter (`ADR-external-evidence-sources`).

#### Design

1. **Configuration**: `[[tool.docs.evidence.sources]]` with `name`, `command`, optional `cwd` and `setup`
   (`CAP-DOCS-contract-evidence#evidence-sources`). `[tool.docs]` gains the `evidence` key beside `namespaces`.
2. **One collection**: `devkit docs evidence` and `devkit docs show` run the pytest collection, then each source in
   declaration order with `DEVKIT_CONTRACT_INDEX` naming a temporary file outside the workspace
   (`#source-run`, `#evidence-from-every-source`); the first failure stops it.
3. **Validation and merge**: each source's `rules` keys pass the marker validation and canonical resolution of the
   plugin, a failing key reported inside `EVIDENCE_SOURCE_FAILED` (`#source-validation`); counting fields are
   trusted as written and count for status (`#source-index`); every reported test carries `source`, a source's tests
   are sorted by node and `collected` sums all sources (`#source-in-the-report`). Each source gets a fresh index path,
   `DEVKIT_WORKSPACE_ROOT` and captured output (`#source-run`).
4. **Failure**: `EVIDENCE_SOURCE_FAILED` with the source's `setup` as `[FIX]` (`#source-failure`); `show` degrades
   to the lookup without statuses, as for the other collection failures (`#lookup-without-a-source`).
5. **Worktree setup**: `.devkit/config.toml` `[worktree] setup` becomes `just init && just viewer install`.
6. **Viewer adoption**: `scripts/viewer.sh contract-index` runs the reporter; tests of the frontend-only
   `CAP-VIEW-repository-viewer` rules get rule-ID tags (`CAP-VIEW-repository-viewer#frontend-contract-tags`,
   `#declared-contract-tags`, `#frontend-evidence-source`, `#no-focused-tests-in-evidence`); `.devkit/config.toml`
   declares the source `viewer`.

Status semantics are unchanged: a rule is `implemented` when a counted test of any source names it.

#### Planning decisions

- No answer envelope: the user's answers reached this turn through the Host for questions no worker envelope
  carried; they are folded here and named in the turn's `worker` summary.
- Mode mapping without a new `reason` value: Vitest `skip` and `todo` map to `skip`, `fails` to `xfail`;
  `skipIf`/`runIf` are evaluated by Vitest at collection and cannot be flagged `conditional`.
- Node ID of a source test: chosen by the source; the viewer's is `<workspace-relative file>::<full test name>`.
- No source timeout, matching the pytest collection.
- Folded from historical Git `1a052c6c5b56fc97cfa13f244afcf68d2486922b:docs/proposals/PROP-frontend-contract-evidence/envelopes/challenger-01.yaml`: supersession of decisions 1, 3 and 4 of `ADR-collected-rule-evidence`;
  source-validation failures inside `EVIDENCE_SOURCE_FAILED`, so `show` degrades as for a stale pytest marker;
  `[tool.docs]` readers check only the `evidence` table shape; sorted source tests; fresh index path, workspace root
  and captured output per source; `only` mode fails the viewer source; `spec-sync` joins the guidance edits.
- Worktree setup (user, historical Git `1a052c6c5b56fc97cfa13f244afcf68d2486922b:docs/proposals/PROP-frontend-contract-evidence/envelopes/answer-01.yaml`): `[worktree] setup` also runs `just viewer install`, so every
  new worktree can collect the viewer source; Node and npm become preconditions of creating a worktree here
  (`ADR-evidence-source-failure`).
- `CAP-DOCS-namespaces` section 3.1 items 1 and 7 are unnamed items (no rule ID), so their change is a non-rule
  edit in `target-docs.md`.

#### Impact

- Packages: `devkit-docs` (evidence feature, `[tool.docs]` parsing), `devkit-viewer` frontend and
  `scripts/viewer.sh`; one bundle role text in `devkit-spec`. No new feature edge: the evidence feature already
  depends on `devkit_docs.features.documents`, which parses `[tool.docs]`.
- Design, domain and operations: unaffected. No design or domain document covers the evidence feature
  (`devkit docs refs CAP-DOCS-contract-evidence`); the operations-facing fact (Node needed for evidence here) is
  stated by the `setup` hint and `CAP-VIEW-repository-viewer` section 6.1.
- Baseline for the outcome: `uv run devkit docs evidence CAP-VIEW-repository-viewer --limit 0` reports
  `implemented=1 unverified=27` at the Planning head (`docs/materials/2026-12/20261204-frontend-contract-evidence/vitest-evidence.md`); a development worker
  reproduces it in its worktree with the source undeclared.

### 4. Lifecycle & Retirement Criteria

- Accepted at `plan-accept`, handed off to `sdd-spec-feature`; the three PADRs become ADRs, and the handoff writes
  the "Superseded in part by" line into `ADR-collected-rule-evidence`.
- Retire the planned markers when Development lands the rules; the replaced rules **Evidence report** and
  **Lookup without collection** are deleted then and their replacements take their names.

