---
id: SPEC-close-sweep-follow-ups
title: Close the small code sweep findings and open feedback
summary: Applies the inexpensive P3 findings of the code sweep since v0.2.0 and settles the four open feedback items, among them the rollback of an interrupted proposal handoff.
status: in-progress
created: 2026-12-22
depends_on:
  - SPEC-apply-code-sweep-findings
related_capabilities: [CAP-DLV-proposal-planning, CAP-DOCS-document-lookup]
related_designs: [DESIGN-proposal-handoff]
workflow: sdd-spec-feature
---

# [SPEC-close-sweep-follow-ups] Close the small code sweep findings and open feedback

## 1. Problem Statement & Motivation

The code sweep in `MAT-graph-cli-code-sweep` counted 67 P3 findings without listing them. The user asked for those that need
a small edit and pay off, together with the open feedback. This spec names each selected item, because the material does not.

One item is a defect: an interrupted `devkit spec proposal handoff` keeps partial files. The others remove a second copy of a
fact, an unused name, a wrong statement or a test that checks less than it claims.

## 2. User Stories

- **US-1** As an agent I can rerun an interrupted handoff.
- **US-2** As an agent I read help, guidance and documents that state the current behavior once.
- **US-3** As a developer I change the decision record schema in one place and trust what a passing test proves.

## 3. Non-Goals

**Scope Excluded** P3 findings that change a CLI contract (option names, JSON paging shapes, `docs show` entrypoint lines),
that need a design choice (viewer discovery, status letter case), that only move code (private helpers between proposal
services, the viewer area tables), that contract tests hold in two instructions on purpose or that `SPEC-compact-document-graph-cli` already settled. `extensions/devkit-dispatch`.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Roll back an interrupted handoff
- **Given** `devkit spec proposal handoff` interrupted by `KeyboardInterrupt` during a write or a move
- **When** the interrupt propagates
- **Then** written files are removed, edited decisions have their former text, moved files are back, the proposal is kept and a rerun succeeds. An interrupt right after a rename loses no file. What a rollback cannot undo is logged as a warning. The later rewriting of references stays outside the rollback, and `CAP-DLV-proposal-planning` names the recovery.

### [AC-02] Read a plan acceptance with one parser
- **Given** the retirement check of a proposal and its `gate:plan-accept` record
- **When** the record is valid or malformed
- **Then** the workflow feature of `devkit-agt` decides on its fields, the check accepts and refuses the same records as before, except that it now refuses a timestamp without a UTC equivalent as the engine does, and still requires `by` to be `user` or `policy`.

### [AC-03] Remove leftovers without a behavior change
- **Given** the unreachable request guard in the policy inspection, the unused and undocumented names of the documents package, the re-exports of the UX reader in the governance feature and the docstring of `capture`
- **When** comparing the source
- **Then** each leftover is gone or correct and the existing tests pass.

### [AC-04] State the whole effect of `--history`
- **Given** `devkit docs list`, `docs search` and `docs graph paths|changes|query`
- **When** reading their help
- **Then** `list` and `search` name the same historical documents, including retired Living Spec documents, and the graph commands refer to that set in one short line.

### [AC-05] Correct the viewer page
- **Given** the viewer page with its English interface
- **When** it loads and shows a document without a status
- **Then** the page declares `lang="en"` and every view says `unknown`. The one-caller frontmatter forwarder is gone.

### [AC-06] Correct guidance and documents
- **Given** the writing instructions, the adaptive-dev constitution, the implementer payload guide, the bundle recommendations and `ARCH-05-1-containers`
- **When** a reader follows them
- **Then** the off-screen example renders, the constitution leaves task routing to the pointer beside it, a leaf knows how to edit files in a sibling worktree, all eight sweep areas are listed and `devkit_adaptive` is among the application packages.

### [AC-07] Make tests prove their claim
- **Given** the tests that wait a fixed time, carry a wrong name, skip a report, count instructions, pin prose or forbid an unrelated word
- **When** the tested behavior breaks
- **Then** the test fails for that reason only. No assertion of a behavior is lost, and a missing graph engine package fails instead of skipping.

## 5. Source feedback

- `FB-interrupted-handoff-keeps-partial-files` (AC-01)
- `FB-ownership-repeats-plan-accept-record-check` (AC-02). The user asked for it before the schema change it waited for.
- `FB-implementer-sibling-edit-approval` (AC-06)
- `FB-adaptive-research-suggestion-substring` (AC-07)
