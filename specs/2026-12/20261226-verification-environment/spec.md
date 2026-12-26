---
id: SPEC-verification-environment
title: Make local verification prerequisites and temporary directories explicit
summary: Help contributors reproduce release and isolated test runs with a capable Git, the pinned tools and temporary projects outside the repository.
status: in-progress
created: 2026-12-26
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-verification-environment] Make local verification prerequisites and temporary directories explicit

## 1. Problem Statement & Motivation

**Purpose.** Contributors can reproduce a verification run without changing their default tools or weakening checks.

An unsupported Git option, a release tool mismatch or a temporary directory below a parent project can
make a test fail even when the behavior under test is correct.

## 2. User Stories

- **US-1**: As a contributor, I want to check the tools a test selection uses before diagnosing failures.
- **US-2**: As a contributor running isolated tests, I want a plain directory to have no enclosing project.

## 3. Non-Goals

**Scope Excluded**. No new preflight gate, version policy, test exclusions or changes to release preparation,
test selection, project discovery or isolated execution.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Check the selected tools

- **Given** a checkout with a commit and the test process's `PATH`
- **When** a contributor follows setup and verification guidance
- **Then** `git --no-lazy-fetch rev-parse HEAD` prints the commit ID and exits 0 with a capable Git.
  If Git rejects the option, the guide explains how to select a compatible executable and retry.
  Only selections exercising release preparation need exact Python and uv matches against
  `scripts/releases/recipe.json`. Fixture environments stay independent and full fallback remains automatic.

### [AC-02] Keep temporary projects independent

- **Given** a root-sensitive test launched through `devkit exec start`
- **When** the contributor follows the verification example
- **Then** the child uses a fresh external directory for `TMPDIR`, `TMP` and `TEMP` and a dedicated
  pytest `--basetemp` below it. The plain fixture lies outside the project and
  `test_outside_git_without_marker_returns_start` passes without a skip.

## 5. Source feedback

- `FB-setup-git-no-lazy-fetch` covers Git history readers.
- `FB-test-affected-release-recipe-preflight` covers conditional release pins.
- `FB-exec-nested-pytest-projects` covers fixture isolation.
