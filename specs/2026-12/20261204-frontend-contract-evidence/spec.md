---
id: SPEC-frontend-contract-evidence
title: Contract evidence from frontend tests
summary: Let rule evidence count frontend (Vitest) tests, so capability rules verified only by the viewer's frontend tests stop reporting unverified.
status: planned
created: 2026-12-04
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-frontend-contract-evidence] Contract evidence from frontend tests

## 1. Problem Statement & Motivation

Handed off from proposal PROP-frontend-contract-evidence on 2026-12-04.
- **Preserved Materials**: `docs/materials/2026-12/20261204-frontend-contract-evidence`
- Target Docs Blueprint: `PROP-frontend-contract-evidence-target` (Living Spec targets for this plan and reconcile.md)

### 1. Background & Hypothesis

`devkit docs evidence` counts only collected pytest items carrying the `contract` marker
(`CAP-DOCS-contract-evidence`). All 27 rules of `CAP-VIEW-repository-viewer` report `unverified` although
Vitest tests under `packages/devkit-viewer/frontend/src/` assert them (for example `api/layout.test.ts`,
`features/knowledge/FormalReading.test.ts`, `features/document/supersession.test.ts`). The status therefore
understates coverage for any capability whose verification lives in a non-Python suite.

Hypothesis: a frontend test can name the rules it verifies in a form a deterministic collector reads, and the
evidence index can merge those items with the pytest index, so these rules report `implemented` under the same
trust-based semantics.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Contract evidence from frontend tests so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### 2. Technical Spike Questions

<!-- Define key uncertainties and technical questions to answer -->
- **Q1**: How does a Vitest test name its rules (a title tag, a helper wrapping `it`/`describe`, a comment
  annotation, or Vitest's own test metadata), and how is an invalid or unresolved ID rejected, mirroring
  `CONTRACT_MARKER_INVALID`?
- **Q2**: How is the frontend index collected: a static scan by devkit (no Node needed), or Vitest's list mode
  run by the project, and is it optional when the frontend toolchain is absent?
- **Q3**: Is the collector generic (any configured non-pytest suite) or limited to the viewer's Vitest suite?

### 3. Proposed Design & Impact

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

