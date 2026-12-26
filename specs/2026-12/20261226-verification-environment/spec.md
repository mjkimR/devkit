---
id: SPEC-verification-environment
title: Make local verification prerequisites and temporary directories explicit
summary: Help contributors reproduce release and isolated test runs with a capable Git, the pinned tools and temporary projects outside the repository.
status: planned
created: 2026-12-26
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

# [SPEC-verification-environment] Make local verification prerequisites and temporary directories explicit

## 1. Problem Statement & Motivation

Handed off from proposal PROP-verification-environment on 2026-12-26.
- **Preserved Materials**: `docs/decisions/materials/2026-12/20261226-verification-environment`

**Purpose.** Contributors can reproduce a verification run without changing their default tools or weakening checks.

## 2. User Stories

- **US-1**: As a developer/agent, I want to implement Make local verification prerequisites and temporary directories explicit so that system capabilities are extended.

## 3. Non-Goals

1. **Scope Excluded**: <what this change will not do>

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Check the selected tools

- **Given** a checkout with a commit
- **When** a contributor follows the setup and verification guidance
- **Then** they can probe the Git on PATH with `git --no-lazy-fetch rev-parse HEAD` and remedy a missing option. They compare Python and uv with the release recipe when release preparation runs. Independent fixtures and full fallback remain intact.

### [AC-02] Keep temporary projects independent

- **Given** a root-sensitive pytest run under `devkit exec start`
- **When** the contributor follows the documented example
- **Then** the child and pytest use fresh temporary paths outside the checkout. Exercise the example and verify that a plain fixture is outside the enclosing project.

## 5. Carried Proposal Notes

Sections of the proposal that did not map to a spec section. Trim or promote them while drafting; they are not contracts.

### Request

Document and exercise these checks in the setup and verification guidance.

- Run `git --no-lazy-fetch rev-parse HEAD` from a checkout with a commit using the Git on the test process's PATH. Explain the remedy when the option is unavailable.
- When the selected tests exercise release preparation, compare the running Python and uv versions with `scripts/releases/recipe.json`. Keep fixture environments independent. Avoid making the release pins a prerequisite for unrelated selections.
- For root-sensitive pytest fixtures under `devkit exec start`, show how to allocate a fresh temporary directory outside the repository and use it for the child process and pytest's `--basetemp`. Verify that a plain fixture directory stays outside the enclosing project.

Start with guidance and reproducible checks. Preserve automatic full-suite fallback and the existing release checks.

### Rationale

Missing Git support, mismatched release tools and a fixture that inherits a parent project can each produce misleading failures. A contributor needs to distinguish these causes without changing the user's normal environment or weakening the tests.

### Source feedback

- `FB-setup-git-no-lazy-fetch`
- `FB-test-affected-release-recipe-preflight`
- `FB-exec-nested-pytest-projects`

