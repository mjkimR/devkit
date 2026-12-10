---
id: SPEC-yaml-nesting-limit
title: Frontmatter nesting past the YAML parser limit is invalid YAML
summary: Defines that frontmatter nested past the YAML library's nesting limit is reported as invalid YAML through FrontmatterError on every supported PyYAML release, and repairs the contract marker registration wording of two ADRs.
status: in-progress
created: 2026-12-10
related_capabilities: [CAP-DOCS-document-model]
related_usecases: []
workflow: sdd-spec-bugfix
---

# [SPEC-yaml-nesting-limit] Frontmatter nesting past the YAML parser limit is invalid YAML

## 1. Problem Statement & Motivation

devkit-core declares `pyyaml>=6.0.1`, so a fresh environment resolves the newest PyYAML. PyYAML 6.0.4's LibYAML
parser stops at a maximum nesting depth of 1,000, while 6.0.3, which the workspace lock pins, has no such limit. The
frontmatter test `test_libyaml_accepts_deeply_nested_yaml_without_switching_parsers` asserts that 10,000-level nesting
parses, so it fails in `just smoke`'s foundation venv and `just smoke` exits 1. The user decided not to pin PyYAML: the
frontmatter contract instead states that input nested past the YAML library's nesting limit is invalid YAML, reported
through the existing `FrontmatterError` path, and the tests prove that on both releases.

Two accepted ADRs also still say only devkit-dist declares the pytest `contract` marker, which stopped being true when
`SPEC-adaptive-kernel-followups` declared it in devkit-core's pytest configuration for the smoke foundation stage.

## 2. Defect Characterization

- **Current behavior**: In an environment with PyYAML 6.0.4, `frontmatter.load_header("k: " + "[" * 10_000 + "0" +
  "]" * 10_000)` raises `FrontmatterError` ("invalid YAML frontmatter at document line 1, column 1003: while
  increasing flow level / exceeded maximum nesting depth"), so the test asserting a parse fails (1 failed, 334 passed,
  1 skipped; `just smoke` exit 1, recorded in `FB-pyyaml-604-nesting-depth-smoke`). With 6.0.3 the same input parses.
  Neither `CAP-DOCS-document-model#frontmatter-grammar` nor the test states what a library nesting limit means, so the
  test pins one release's behavior.
- **Expected behavior and its basis**: By the user's decision, frontmatter nested past the YAML library's nesting
  limit is invalid YAML: `load_header` and `parse` raise `FrontmatterError` whose message starts with
  `invalid YAML frontmatter`, carries the 1-based document line and column of the parser mark and the parser's
  problem text, never another exception, and never retries with another parser. The basis is
  `CAP-DOCS-document-model#frontmatter-grammar` (one LibYAML safe boundary, parser marks as document positions, no
  fallback to Python parsing), extended with the nesting-limit sentence. The ADR wording repair keeps each decision's
  meaning (`ADR-contract-marker-plugin`, `ADR-warning-contract-validation`).
- **Behavior to preserve**: Moderate nesting below every release's limit still parses; Python's `RecursionError`
  during construction stays `FrontmatterError("invalid YAML frontmatter: nested too deeply")`; other invalid YAML,
  duplicate keys, non-mapping headers and non-string keys keep their `FrontmatterError` messages
  (`test_invalid_headers`, `test_libyaml_rejects_invalid_header`, `test_parser_mark_uses_document_line_and_column`);
  a missing LibYAML binding stays `YAML_BINDING_UNAVAILABLE` (`test_missing_libyaml_is_a_distinct_dependency_error`).
- **Reproduction conditions**: `uv run --with pyyaml==6.0.4 pytest
  packages/devkit-core/tests/unit/core/test_frontmatter.py -k deeply_nested` from the repository root, or `just smoke`
  (its foundation venv resolves PyYAML 6.0.4).

## 3. Non-Goals

1. **Scope Excluded**: No PyYAML version pin or upper bound, no nesting limit of devkit's own, no change to the
   library's limit outside tests, no pure-Python fallback and no new error code: the existing `FrontmatterError` path
   reports the limit. The ADR repair changes no decision.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Nesting past the library limit is an invalid-YAML report

- **Given** a LibYAML parser whose nesting limit is lower than a header's nesting depth (the limit forced in the test,
  so the result does not depend on the installed PyYAML release)
- **When** `load_header` or `parse` reads that header
- **Then** it raises `FrontmatterError` whose message starts with `invalid YAML frontmatter at document line`, names
  the document line and column of the parser mark and contains the parser's problem text, and no other exception
  escapes

### [AC-02] Deep nesting never crashes or switches parsers on the installed release

- **Given** the installed PyYAML release (6.0.3 or 6.0.4) and a header nested 10,000 levels deep
- **When** `load_header` reads it with the pure-Python `yaml.SafeLoader` made unusable
- **Then** the result is either the parsed mapping containing `k` or a `FrontmatterError` starting with
  `invalid YAML frontmatter`, and the pure-Python loader is never used

### [AC-03] Nesting within the limit keeps parsing

- **Given** a header nested 100 levels deep
- **When** `load_header` reads it on either release
- **Then** it returns a mapping whose `k` value holds the nested lists, and the other invalid-header and
  missing-binding tests keep passing unchanged

### [AC-04] The frontmatter contract states the nesting-limit behavior

- **Given** `CAP-DOCS-document-model#frontmatter-grammar`
- **When** it is read
- **Then** it states that frontmatter nested past the YAML library's nesting limit is invalid YAML, reported like any
  other parse error and never parsed with another parser, and `devkit rules check` reports no violation

### [AC-05] The ADRs name both marker declarations

- **Given** `ADR-contract-marker-plugin` Decision Outcome clause 7 and section 6, and the context section of
  `ADR-warning-contract-validation`
- **When** they are read
- **Then** they say devkit-dist and devkit-core declare the `contract` marker in ini, and every decision clause keeps
  its meaning

## 5. Source feedback

- `FB-pyyaml-604-nesting-depth-smoke` (scope `repo`): resolved by this unit.
