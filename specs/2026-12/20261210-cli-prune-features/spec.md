---
id: SPEC-cli-prune-features
title: 'Prune feature CLI leaves: rules context, workflow checks, exec logs, docs area, docs supersession, adaptive show/return'
summary: Remove unused or duplicated leaf commands across devkit-agt, devkit-docs and devkit-adaptive, folding docs supersession into docs refs and adaptive assignment show/return into list/verify.
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-GOV-rules-engine, CAP-DLV-cli-and-output, CAP-DLV-workflow-definitions, CAP-HARN-isolated-execution, CAP-HARN-command-mount, CAP-DOCS-document-lookup, CAP-DOCS-document-model, CAP-DLV-adaptive-assignments, CAP-DLV-adaptive-development]
related_usecases: [UC-find-the-right-documents]
workflow: sdd-spec-feature
---

# [SPEC-cli-prune-features] Prune feature CLI leaves: rules context, workflow checks, exec logs, docs area, docs supersession, adaptive show/return

## 1. Problem Statement & Motivation

Each leaf command is a surface an agent reads in help output, reference docs and capability text, and one the
project maintains with tests and contract rules. Six leaves have no caller of their own or duplicate another
command:

- `devkit rules context` is cited only by its own rule (`CAP-GOV-rules-engine`) and the reference docs.
- The hidden `devkit workflow checks` and its `ListChecksUseCase` serve no workflow, skill or test outside itself.
- `devkit exec logs` repeats evidence that `exec status` and `exec wait` already return as log paths.
- The `devkit docs area` command has no agent caller; the viewer reads the same rollup through `AreaListUseCase` and
  `AreaRollupUseCase` in process.
- `devkit docs supersession` has one caller, the `adr-consolidation` playbook, and is a reference query that belongs
  with `devkit docs refs`.
- `devkit adaptive assignment show` repeats the matching `list --format json` item, and `return` is always followed
  by `verify`.

The user decided each removal or merge (decisions 1-7 of the Development payload, `by: user`).

## 2. User Stories

- **US-1**: As an agent reading `devkit --help` and the reference docs, I want only the commands I use, so that
  command discovery costs less context.
- **US-2**: As the ADR consolidation playbook, I want a decision's supersession pairs from `devkit docs refs`, so that
  one reference command answers every reference question (`UC-find-the-right-documents`).
- **US-3**: As a Host delegating under adaptive-dev, I want to record a return and verify it in one command and read
  an assignment from `list`, so that the assignment loop has fewer steps.

## 3. Non-Goals

1. **Scope Excluded**: `rules phases`, `rules test`, `workflow validate/new/bind/show/list/handoff`, every
   `workflow envelope` subcommand, `exec start/list/status/wait/cancel/clean`, `AreaListUseCase`,
   `AreaRollupUseCase`, the `devkit.docs.blockers` provider where the use case or viewer consumes it, the hook asset
   kind, search, the viewer and adaptive-dev itself stay unchanged.
2. **Scope Excluded**: the files a sibling unit owns (`packages/devkit/README.md`, `packages/devkit/pyproject.toml`,
   devkit-dist, devkit-catalog, the spec-orchestrate skill, `.devkit/architecture.toml`, the glossary,
   `ARCH-05-2-components`, the reference README, `guides/`, `CAP-DIST-*`, `CAP-HOST-*`, `CAP-WT-*`, `CAP-VIEW-*`,
   `CAP-DLV-maintenance-history`, `CAP-COLL-*`). Their stale lines are reported, not edited.
3. **Scope Excluded**: deprecation aliases or shims for removed commands; a removed command fails like any unknown
   command.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] `devkit rules context` is removed

- **Given** this repository after the change
- **When** an agent runs `uv run devkit rules context README.md`
- **Then** the command exits `2` with Click's unknown-command usage error, `uv run devkit rules --help` lists no
  `context`, the hidden `phases` and `test` stay callable (`--help` exits `0`), `CAP-GOV-rules-engine` no longer holds the explicit read companion
  rule or the rules that govern only its output, and `docs/development/reference/rules.md` no longer documents it.

### [AC-02] `devkit workflow checks` and `ListChecksUseCase` are removed

- **Given** this repository after the change
- **When** an agent runs `uv run devkit workflow checks`
- **Then** it exits `2` with Click's unknown-command usage error, no source defines or imports `ListChecksUseCase`,
  `workflow validate`, `new`, `bind`, `show`, `list`, `handoff` and every `envelope` subcommand keep their tests
  passing, and `CAP-DLV-cli-and-output`, `CAP-DLV-workflow-definitions` and `docs/development/reference/workflow.md`
  name no `workflow checks` command.

### [AC-03] `devkit exec logs` is removed

- **Given** this repository after the change
- **When** an agent runs `uv run devkit exec logs <run-id>`
- **Then** it exits `2` with Click's unknown-command usage error, `exec status` and `exec wait` still return the
  log evidence paths, the isolated-execution e2e tests assert those paths instead of `logs` output, and
  `CAP-HARN-isolated-execution` and `docs/development/reference/exec.md` name no `logs` operation.

### [AC-04] The `devkit docs area` CLI is removed and its use cases stay

- **Given** this repository after the change
- **When** an agent runs `uv run devkit docs area documents`
- **Then** it exits `2` with Click's unknown-command usage error, `AreaListUseCase` and `AreaRollupUseCase` remain
  importable from `devkit_docs.features.evidence.usecases.area` with their tests passing, the `devkit.docs.blockers`
  provider stays registered where the use case consumes it with wording that names the use case instead of the
  command, and `CAP-DOCS-document-lookup` §3.9 and the devkit-docs README name no `docs area` command.

### [AC-05] `devkit docs refs --supersedes` replaces `devkit docs supersession`

- **Given** an ADR `B` whose `supersedes` names ADR `A` with a partial-supersession statement
- **When** an agent runs `uv run devkit docs refs B --supersedes --direction out` and
  `uv run devkit docs refs A --supersedes --direction in`
- **Then** each prints one `[REF: <other ID> path= status= scope=partial line= text=]` line for the pair, then the
  `[PAGE: ...]` line, and exits `0`; JSON items carry `id`, `path`, `status`, `scope`, `line` and `text`;
  `scope=whole` marks a pair whose earlier ADR is `superseded` with `superseded_by` naming the later one.

### [AC-06] `refs --supersedes` refuses a non-decision subject and the old command is gone

- **Given** this repository after the change
- **When** an agent runs `uv run devkit docs refs CAP-DOCS-document-lookup --supersedes`, or passes a rule ID
  `<CAP ID>#<slug>` with `--supersedes`, or runs `uv run devkit docs supersession <ID>`
- **Then** the first two exit `2` with `ARGUMENT_INVALID` naming an ADR or PADR ID as the fix, the last exits `2`
  with Click's unknown-command usage error, `refs` without `--supersedes` prints exactly what it printed before, and
  the `adr-consolidation` playbook and its pinning test name `devkit docs refs <ID> --supersedes`.

### [AC-07] `devkit adaptive assignment show` is removed

- **Given** a recorded assignment `a1`
- **When** an agent runs `uv run devkit adaptive assignment show a1`
- **Then** it exits `2` with Click's unknown-command usage error, `uv run devkit adaptive assignment list --all
  --format json` returns an item for `a1` with every recorded field `show` returned (goal, grant, write scope,
  governing documents, dependencies, declared checks, current return and close), and the adaptive bundle references
  read assignments from `list --format json`.

### [AC-08] `assignment verify` records the return that `return` recorded

- **Given** an open assignment `a1` whose worktree holds committed work inside its write scope
- **When** an agent runs `uv run devkit adaptive assignment verify a1 --status completed --check tests=pass`
- **Then** the ledger gains the `returned` event and the `verified` event, the status is `verified`, the command
  exits `0` with the existing verification output, and `uv run devkit adaptive assignment return a1 ...` exits `2`
  with Click's unknown-command usage error.

### [AC-09] `assignment verify` keeps re-verification and its refusals

- **Given** an assignment `a1`
- **When** `verify a1` runs without `--status` on a returned assignment, without `--status` on an assignment that
  has no return, or with `--status needs_input`
- **Then** the first re-verifies the current return as before, the second exits `2` with
  `ADAPTIVE_ASSIGNMENT_NOT_RETURNED`, and the third records the return and exits `1` with
  `ADAPTIVE_RETURN_NOT_COMPLETED` and status `rejected`; a refusal before verification (an invalid `--status`, an
  unresolved `--final`, an unavailable worktree) exits `2` and appends no event.

### [AC-10] The decision record and the pruned surface agree

- **Given** the change
- **When** `uv run devkit rules check` runs
- **Then** it reports no violation, a new ADR records the removals with one partial-supersession statement per
  earlier ADR whose decision it replaces, each earlier ADR carries the matching pointer, and no Living Spec
  document inside this unit's write scope names a removed command as current.

## 5. Assumptions

1. `CAP-GOV-rules-engine` rules 4-6 (bounded excerpts, transient reminder suppression, bounded memo failure) govern
   only the output of `rules context`; they retire with rule 3, and the session memo and excerpt code retire where
   nothing else uses them.
2. `assignment show` is removed rather than aliased: the matching `list --format json` item already carries every
   field `show` printed except the event history, and no guidance reads that history.
3. `verify --status` appends the return and the verification in one ledger transaction, so a refusal before
   verification leaves the ledger unchanged; a non-`completed` return is still recorded and verifies as `rejected`.
4. `CAP-DLV-adaptive-assignments` is the contract that defines `devkit adaptive assignment`; the payload's
   `CAP-DLV-adaptive-development` entry covers it as a recorded scope extension of the adaptive task.
