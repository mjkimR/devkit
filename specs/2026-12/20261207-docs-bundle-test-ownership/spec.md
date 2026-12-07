---
id: SPEC-docs-bundle-test-ownership
title: Move docs bundle guidance tests to devkit-docs
summary: 'Close FB-docs-bundle-guidance-pinned-from-spec-tests: tests that pin docs bundle text move from the devkit-spec test tree to devkit-docs, matching source ownership.'
status: in-progress
created: 2026-12-07
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-docs-bundle-test-ownership] Move docs bundle guidance tests to devkit-docs

## 1. Problem Statement & Motivation

Tests that pin the wording of the `docs` bundle (`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/`) live in
the `devkit-spec` test tree. The `devkit-spec` helper `spec_support.bundle_text.raw` routes every `instructions/`,
`seed/` and `templates/` path except `templates/proposal.md` to the docs bundle, so files such as
`packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py` assert docs instructions and templates.
The repository guide requires tests to mirror source ownership. A payload that changes docs bundle guidance and scopes
`packages/devkit-docs/tests/` therefore misses the test that pins the edited text, and the worker needs a
cross-package scope extension to update it.

## 2. User Stories

- **US-1**: As a developer agent changing docs bundle guidance, I want every test that pins only that guidance under
  `packages/devkit-docs/tests/`, so that a docs bundle change stays inside one package's write scope.
- **US-2**: As a maintainer, I want tests that check the spec bundle's relationship to docs bundle files to stay in
  `devkit-spec` with a recorded reason, so that cross-bundle contracts keep one owner.

## 3. Non-Goals

1. **Scope Excluded**: no change to any package `src/` tree, bundle text, `docs/` document or `.devkit/managed/`
   file; this is a test-only restructuring with no behavior change.
2. **Scope Excluded**: no new or strengthened assertion beyond what the moved tests already check, and no
   deduplication against overlapping docs tests (for example `test_generic_subagents.py`).
3. **Scope Excluded**: tests that apply docs bundle rules or install the docs bundle as part of a spec workflow stay
   where they are; they check a cross-bundle contract, not docs bundle text.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Docs-only tests run from the devkit-docs test tree
- **Given** the inventory in `plan.md` section 2 classifies each `devkit-spec` test that reads docs bundle files
- **When** `uv run pytest packages/devkit-docs/tests/integration/bundles/docs` runs
- **Then** it exits 0 and collects every class (a) test under its original function name and the docs part of every
  class (c) test under the name `plan.md` section 2 gives it, each with its original parametrization

### [AC-02] devkit-spec keeps only spec and cross-bundle tests
- **Given** the moves of AC-01
- **When** `rg -n "DOCS /|bundle_text\.DOCS" packages/devkit-spec/tests` runs
- **Then** every match is in a test the inventory classifies (b), and `spec_support.bundle_text.raw` resolves every
  bundle-relative string path in the spec bundle only
- **And** `uv run pytest packages/devkit-spec/tests/integration/bundles packages/devkit-spec/tests/e2e/package`
  exits 0

### [AC-03] No assertion is lost
- **Given** the moved tests and the split remainders
- **When** the `assert` statements and `assert_rule`/`states_rule` calls are counted per function at the diff_scope
  base and at the head
- **Then** every base assertion appears with unchanged operands in exactly one function at the head, except that a
  split parametrized test repeats its one `assert` statement in both parts: 147 at base (86 `assert` statements, 61
  rule calls) and 148 at head (87 and 61)
- **And** every base parametrized case runs at the head: 37 collected cases at base and 41 at head, the four added
  cases being the split parts

### [AC-04] devkit-docs tests stay independent of devkit-spec
- **Given** the new and extended devkit-docs tests and support
- **When** `rg -n "import devkit_spec|from devkit_spec|spec_support" packages/devkit-docs/tests` runs
- **Then** it finds no match (exit 1): no devkit-docs test or helper imports a devkit-spec module or test helper

### [AC-05] The source feedback is resolved
- **Given** `FB-docs-bundle-guidance-pinned-from-spec-tests` is `open`
- **When** the change is verified
- **Then** its `status` is `resolved` and its Disposition names `SPEC-docs-bundle-test-ownership` with the verification
  evidence

## 5. Source feedback

- `FB-docs-bundle-guidance-pinned-from-spec-tests` (scope `repo`): direct fix. Move the docs bundle text assertions
  into `packages/devkit-docs/tests/`; keep cross-bundle contract tests in `devkit-spec` with a reason.

## 6. Assumptions

- The docs bundle includes its `rules/`, `subagents/`, `AGENTS.md` and `bundle.toml` besides the `instructions/`,
  `seed/` and `templates/` paths the helper routed; tests that read those docs-only files directly are in the
  inventory too.
- A test whose assertions read only docs bundle files is class (a) even when a spec role motivated it; the motivation
  stays as a comment in the moved test.
- A source-file read is an `integration` test by the `testing` instruction, so the milestone template assertion of the
  `e2e/package` test moves into the devkit-docs `integration` tier.
