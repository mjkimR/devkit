---
id: SPEC-maintenance-sweep-checklists
title: Extend the maintenance sweep checklists
summary: Add a CLI surface checklist and strengthen the tests, performance, refactor and docs-drift checklists and the sweep router, raising the sweep size cap to 36 KiB.
status: in-progress
created: 2026-12-10
related_capabilities:
  - CAP-DLV-maintenance-sweep
related_usecases:
  - UC-run-a-maintenance-sweep
workflow: sdd-spec-feature
---

# [SPEC-maintenance-sweep-checklists] Extend the maintenance sweep checklists

## 1. Problem Statement & Motivation

The `maintenance/sweep` playbook (`CAP-DLV-maintenance-sweep`) holds one router and four checklists. Compared with
the code-sweep skill the user maintains elsewhere, its checklists lack concrete places to look: the tests area names
no test smells, no slowest-tests baseline and no skip listing; the performance area names no candidate patterns; the
refactor area has no tool-first dead-code step or confidence tiers; docs drift has no finding labels; and the CLI
surface is six review questions inside the refactor checklist, with no usage evidence classes and no removal rating.
The router also lacks area detection, a cross-batch finder, a search-precision warning and a recorded baseline check.

The user decided to add a fifth area, CLI surface, and to strengthen the other checklists and the router with
judgment criteria adapted from code-sweep, keeping the sweep's decision-round model: the sweep has no apply mode, so
nothing added here describes applying a change. The total size cap rises from 25600 to 36864 bytes.

## 2. User Stories

- **US-1**: As a developer running a sweep, I want each checklist to name concrete places to look and how to rate
  them, so that the agent finds the same classes of cost a dedicated sweep would.
- **US-2**: As a developer with a command-line tool, I want a CLI surface area that rates every command by usage
  evidence, so that a removal proposal reaches the decision round only with that evidence and as a contract change.
- **US-3**: As the agent running the sweep, I want the router to tell me which areas apply to this repository and what
  baseline to record, so that I ask only what the repository does not answer.

This extends `UC-run-a-maintenance-sweep`: the selectable areas gain CLI surface.

## 3. Non-Goals

1. **Scope Excluded**: no MCP surface area, docs-compress word lists, docs split area or per-stack files.
2. **Scope Excluded**: no apply mode and no apply, execute or verify-after-apply procedure in any checklist; the CLI
   surface area states the verification an agreed removal's work item records, not how to remove it.
3. **Scope Excluded**: no change to the per-file cap (12288 bytes), the entry gate, the decision-round dispositions,
   the `devkit playbook` commands or the bundle version.
4. **Scope Excluded**: the completed `SPEC-maintenance-sweep` and the decision of `ADR-maintenance-sweep` stay as
   they are.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The router adds the CLI surface area and run-level checks
- **Given** `playbooks/sweep/SKILL.md`
- **When** it is read
- **Then** its routing table has exactly five rows, in run order `references/cli-surface.md`,
  `references/refactor.md`, `references/performance.md`, `references/tests.md`, `references/docs-drift.md`, each with
  a read condition; the intake offers only the areas the repository shows (CLI surface when a CLI entry point is
  declared) and asks when that is unclear; it records the baseline check command and its result, and with no test
  command asks for one and otherwise records `no tests`; it runs one cross-batch finder when an area ran in more than
  one batch; it warns that a bare-word search proves nothing; and it states that chasing `P2` to zero invites
  over-cleanup

### [AC-02] The CLI surface checklist rates commands by usage evidence
- **Given** `references/cli-surface.md`
- **When** it is read
- **Then** it locates entry points and enumerates every command through help output by full command path; searches
  usage by qualified command path and handler symbol and warns against bare-word search; lists at least six usage
  evidence classes; rates each command High, Medium or Low, with only a Low command whose every evidence class is clean
  a removal candidate and "no usage data" needing its own explicit confirmation; classifies a removal as a contract
  change in the decision round; names the verification an agreed removal records (the removed command exits 2, each
  replacement runs); and holds the CLI review questions that `references/refactor.md` no longer holds

### [AC-03] The tests checklist names smells, a timing baseline and skips
- **Given** `references/tests.md`
- **When** it is read
- **Then** it holds a test-smell list, a step that records the runner's slowest-tests report (for pytest
  `--durations=0 -rxXs`) after the resource inspection, a listing of skip, xfail and focus markers, and the case of a
  repository with no test command; its existing native-check, resource and comparable-measurement items stay

### [AC-04] The performance checklist names candidate checks and a measurement field
- **Given** `references/performance.md`
- **When** it is read
- **Then** it lists candidate checks for per-call client construction, outbound calls without a timeout, quadratic
  membership tests, N+1 queries (with a required query count or measurement, or `not countable` with its reason) and
  startup imports, and the per-finding record has a measurement field; the measurement protocol stays

### [AC-05] The refactor checklist runs a dead-code tool first with confidence tiers
- **Given** `references/refactor.md` and `SKILL.md`
- **When** they are read
- **Then** `refactor.md` runs an already configured dead-code tool before manual search, installs none, and records
  each unused-code candidate with a confidence tier of 100, 90 or 60; its code and guidance review questions,
  consolidation rules, reduction grounds and preservation evidence stay; `SKILL.md` still states that AI origin is
  never a finding

### [AC-06] The docs-drift checklist labels findings and checks volatile detail
- **Given** `references/docs-drift.md`
- **When** it is read
- **Then** each finding carries one label of `WRONG`, `STALE`, `MISSING` or `CONFLICT`, and a volatile-detail check
  flags enumerations the code already defines; its general and conditional docs/spec items stay

### [AC-07] The playbook stays compact and self-contained
- **Given** the playbook directory
- **When** its files are measured and scanned
- **Then** it holds exactly `SKILL.md` and the five references, totalling at most 36864 bytes, each at most 12288
  bytes; none cites a repository document ID and no reference names another reference; the bundle's sync deploys
  exactly these six files and `bundle.toml`

### [AC-08] The Living Spec describes five areas
- **Given** `docs/`
- **When** `uv run devkit rules check` runs
- **Then** it reports no error; `CAP-DLV-maintenance-sweep` names five references, the CLI surface area and a total
  cap of 36864 bytes; `UC-run-a-maintenance-sweep` lists the CLI surface area

## 5. Assumptions

1. CLI surface runs first, before refactor: a proposed command removal changes which handlers refactor reports as
   unused, as in code-sweep's order.
2. The CLI review questions move from `refactor.md` into `cli-surface.md` instead of being repeated; refactor keeps
   the code and guidance surfaces.
3. Adding an area changes no Decision Outcome clause of `ADR-maintenance-sweep` (one sweep playbook with per-area
   checklists, application through the development workflow); its "four checklists" and "about 25 KB" describe the
   decision's context and stay as history, so no new ADR is needed.
