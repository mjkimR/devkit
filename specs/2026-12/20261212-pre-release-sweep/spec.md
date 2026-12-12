---
id: SPEC-pre-release-sweep
title: Reduce CLI startup cost and reconcile pre-release findings
summary: Load spec commands on demand, consolidate proposal and Git helpers, and align four documentation passages with existing behavior.
status: completed
created: 2026-12-12
related_capabilities: [CAP-DLV-project-policy, CAP-DLV-proposal-authoring, CAP-DLV-adaptive-kernel, CAP-DLV-codex-dispatch]
related_usecases: [UC-drive-development-to-integration]
workflow: sdd-spec-feature
---

# [SPEC-pre-release-sweep] Reduce CLI startup cost and reconcile pre-release findings

## 1. Problem Statement & Motivation

The pre-release sweep found that a policy query loads unrelated commands, two checks repeat their inputs or logic,
and four passages obscure existing behavior. The user selected all seven recommendations with behavior preserved.

## 2. User Stories

- **US-1** As an agent querying policy, I want only the requested command loaded so startup stays inexpensive.
- **US-2** As a maintainer, I want one owner for each repeated check and accurate instructions for existing operations.

## 3. Non-Goals

- **Scope Excluded** Removing commands, changing options, error codes or files, splitting guides, reorganizing
  tests and publishing a release.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Load only the requested command
- **Given** a fresh devkit process with the spec plugin
- **When** the agent runs `devkit spec policy`
- **Then** it exits 0 with the same policy and loads no unrelated spec command module. All seven direct commands
  remain discoverable. Unknown names still exit 2. Warm median savings exceed the interleaved noise floor.

### [AC-02] Reject creation flags without modifying an existing proposal
- **Given** a proposal bundle without a blueprint
- **When** a caller supplies `--with-target-docs` and any of the eleven creation options
- **Then** the caller receives `ARGUMENT_INVALID` with the same ordered flags and no file change.

### [AC-03] Resolve adaptive Git facts consistently
- **Given** a repository or linked worktree
- **When** a boundary or plan resolves its common directory and commit
- **Then** the same paths and full commit IDs result. Invalid revisions still raise `ADAPTIVE_REVISION_UNRESOLVED`.

### [AC-04] Align current instructions
- **Given** the dispatch reference, tooling description, root README and delivery use case
- **When** a maintainer follows their instructions
- **Then** the workspace filter, shared source index, module discovery and synchronous fallback are explicit.
  The complete asynchronous eligibility paragraph occurs once in `CAP-DLV-delivery-workflows` §4.8.
