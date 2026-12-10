---
id: SPEC-adaptive-kernel-followups
title: Adaptive kernel follow-ups
summary: Replaces the removed adaptive-dev builder role example in subagent-type guidance and registers the contract pytest marker for the foundation-only smoke stage.
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-HARN-agent-guidance, CAP-DOCS-contract-evidence]
related_usecases: []
workflow: sdd-spec-bugfix
---

# [SPEC-adaptive-kernel-followups] Adaptive kernel follow-ups

## 1. Problem Statement & Motivation

`SPEC-adaptive-orchestration-kernel` left two defects recorded as follow-up feedback. Authors who follow the
subagent-type guidance are pointed at an adaptive-dev role that no longer exists, and the `just smoke` release check
stops at its foundation-only stage, so no later smoke stage runs.

## 2. Defect Characterization

- **Current behavior**:
  - The authoring bundle's `skill-authoring/references/roles.md` and `CAP-HARN-agent-guidance` illustrate a child that
    holds commit authority or worktree ownership with "adaptive-dev's builder role". The kernel recast removed that
    role; adaptive-dev roles now run on the docs bundle's generic subagents. The authoring bundle test
    `test_skill_local_roles_default_to_role_worker` asserts the word `builder`.
  - `just smoke` exits 2 at "foundation-only consumer": the stage runs
    `pytest -c packages/devkit-core/pyproject.toml` with `--strict-markers` in a venv holding only the core and
    advisory wheels, and four devkit-core test files use `@pytest.mark.contract`, which only
    `packages/devkit-dist/pyproject.toml` registers. Collection fails with `'contract' not found in markers`.
- **Expected behavior and its basis**:
  - The example names a role that exists: adaptive-dev's implementer role, which runs on the docs bundle's
    `implementer` subagent and commits only with its brief's commit authority (`CAP-DLV-adaptive-development` role
    table).
  - A package whose tests use `@pytest.mark.contract` and run without devkit-docs registers the marker in its own
    pytest configuration, as devkit-dist already does (`CAP-DOCS-contract-evidence`), so the foundation stage collects
    and passes.
- **Behavior to preserve**: the rest of the roles reference and its assertions; workspace pytest runs, where the
  devkit-docs `devkit-contract` plugin registers and validates the marker; `just test-dist`; every later smoke stage.
- **Reproduction conditions**:
  - `rg -n builder` over the roles reference, its test and `CAP-HARN-agent-guidance`.
  - The foundation stage alone: a fresh venv with the built devkit-core and devkit-advisory wheels plus pytest, then
    `pytest -c packages/devkit-core/pyproject.toml --rootdir packages/devkit-core -p no:cacheprovider packages/devkit-core/tests -q`;
    end to end, `just smoke`.

## 3. Non-Goals

1. **Scope Excluded**: other adaptive-dev wording, the smoke script's stage layout, and smoke failures unrelated to
   the marker, in the foundation stage or after it (reported, not fixed).

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The subagent-type example names an existing role
- **Given** the authoring bundle's roles reference and `CAP-HARN-agent-guidance`
- **When** a reader reaches the commit-authority or worktree-ownership exception
- **Then** both name adaptive-dev's implementer role on the `implementer` subagent, neither contains `builder`, and
  the authoring bundle test asserts the new example and the absence of `builder`

### [AC-02] The foundation-only stage collects the contract marker
- **Given** a venv holding only the devkit-core and devkit-advisory wheels and pytest
- **When** the smoke foundation stage runs the devkit-core tests with `--strict-markers`
- **Then** pytest collects every devkit-core test with no `'contract' not found in markers` error, and the stage's
  remaining outcome depends only on the test results, not on marker registration

### [AC-03] Workspace runs keep validating the marker
- **Given** the workspace venv with devkit-docs installed
- **When** `just test-affected` runs the devkit-core tests
- **Then** the `devkit-contract` plugin still validates `@pytest.mark.contract` rule IDs and the tests pass

## 5. Source feedback

- `FB-builder-role-example-after-kernel-recast` (scope repo)
- `FB-smoke-foundation-stage-contract-marker` (scope repo)
