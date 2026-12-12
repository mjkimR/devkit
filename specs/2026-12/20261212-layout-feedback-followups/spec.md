---
id: SPEC-layout-feedback-followups
title: Layout feedback follow-ups
summary: Resolve the two open feedback records the workspace layout batch left, listing new --with-target-docs among the writes ProposalInPlanningError refuses and documenting how a proposal declares a new top-level directory under RULE-proposal-boundaries.
status: in-progress
created: 2026-12-12
related_capabilities:
  - CAP-GOV-spec-rules
  - CAP-DLV-proposal-planning
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-layout-feedback-followups] Layout feedback follow-ups

## 1. Problem Statement & Motivation

The 2026-12-11/12 batches (SPEC-feedback-followups, SPEC-workspace-layout-and-docs) left two open feedback records
whose fixes fell outside those units' write scopes. The user asked to clear open feedback and follow-ups after the
layout batch landed.

### Source feedback

Agreed scope (Host intent; the user asked for the feedback work and follow-ups to proceed):

- `FB-in-planning-error-docstring-omits-target-docs`: add `new --with-target-docs` on an existing bundle to the refused
  writes the `ProposalInPlanningError` docstring lists (`packages/devkit-spec/src/devkit_spec/base/errors.py`); docstring
  only, no behavior change.
- `FB-boundaries-cannot-name-new-top-level-roots`: let a proposal declare a not-yet-existing top-level directory it
  creates without a `RULE-proposal-boundaries` warning, or document the accepted convention (a new top-level path filled
  only by moves is covered by the owned source directory it moves from). Development picks the smaller correct option
  and keeps the rule's capability/reference docs and remediation text in step.

## 2. User Stories

- **US-1**: As a maintainer reading `ProposalInPlanningError`, I want its docstring to name every write that raises it,
  so that I find `new --with-target-docs` without reading `proposals/usecases/scaffold.py`.
- **US-2**: As a Planning executor whose proposal creates a new top-level directory, I want the rule's remediation,
  guide and capability text to tell me how to declare it, so that I clear `RULE-proposal-boundaries` without owning
  the repository root or guessing.

## 3. Non-Goals

1. **Scope Excluded**: No change to which entries `RULE-proposal-boundaries` accepts: an `owns` entry naming a
   not-yet-existing top-level directory still warns. No new frontmatter key, entry marker or proposal-text parsing.
2. **Scope Excluded**: No behavior change to `ProposalInPlanningError` or any command that raises it.
3. **Scope Excluded**: The proposal template comment and the spec bundle's `planning.md` step 5 keep their general
   "nearest existing parent" wording; the rule's remediation and guide carry the top-level case.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The in-planning error docstring lists every refused write

- **Given** `packages/devkit-spec/src/devkit_spec/base/errors.py`
- **When** a maintainer reads the `ProposalInPlanningError` docstring
- **Then** the list of refused writes that exit `2` names `padr`, `new --decomposed-from` and
  `new --with-target-docs` on an existing bundle, and no code outside the docstring changes

### [AC-02] The remediation names the new top-level directory convention

- **Given** a `draft` proposal whose `boundaries.owns` names a top-level directory that does not exist (`libs/`)
- **When** `devkit rules check` runs on it
- **Then** exactly one `RULE-proposal-boundaries` warning is reported for that entry with the unchanged message, and its
  remediation states that a new top-level directory gets no `owns` entry and is named in the proposal text

### [AC-03] Guide and capabilities document the convention

- **Given** the rule guide (`devkit rules explain RULE-proposal-boundaries`), `CAP-GOV-spec-rules` §3.12 and the
  `target_area` row of `CAP-DLV-proposal-planning`
- **When** a Planning executor looks up how to declare a top-level directory Development will create
- **Then** each states the same convention: the repository root is never an `owns` entry; the proposal leaves the new
  directory out of `owns` and names it in the proposal text; a directory filled only by moves is covered by the owned
  directory its content moves from; Development writes the new path in its `_Boundary:` entries

### [AC-04] Source feedback is resolved

- **Given** the two source feedback records
- **When** the implementation and its tests pass review
- **Then** both carry `status: resolved` and a Disposition naming `SPEC-layout-feedback-followups`, the outcome and
  the verification evidence

## 5. Assumptions

- The documented convention is the smaller correct option for `FB-boundaries-cannot-name-new-top-level-roots`:
  accepting a missing top-level entry when the proposal text names it would need proposal-body parsing and would
  change the "nearest existing parent" form `ADR-proposal-acceptance` fixed (no new frontmatter
  key or entry marker), so it would need a superseding ADR. The convention only states what that form means when the
  nearest existing parent is the repository root, which no entry can own; it changes no decision.
- A new top-level directory with new content (not only moves) follows the same text-and-`_Boundary:` form as a path a
  `depends_on` prerequisite creates: the proposal text is the scope authority, and Development's `_Boundary:` names it.
