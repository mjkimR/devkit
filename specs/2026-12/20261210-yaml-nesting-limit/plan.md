---
id: PLAN-yaml-nesting-limit
spec: SPEC-yaml-nesting-limit
---

# Technical Plan: `SPEC-yaml-nesting-limit` Frontmatter nesting past the YAML parser limit is invalid YAML

## 1. Constitution & Invariant Review

None. `CAP-DOCS-document-model#frontmatter-grammar` already requires one LibYAML safe boundary, document-relative
parser marks and no fallback to Python parsing; this unit adds the nesting-limit case to that rule without changing a
MUST, so no ADR is needed. The two ADR edits are wording repairs that keep each decision (constitution section 2):
`ADR-contract-marker-plugin` clause 7 and section 6 and the context of `ADR-warning-contract-validation` gain
devkit-core as the second package that declares the `contract` marker in ini, the fact
`packages/devkit-docs/tests/integration/package/test_pytest_configuration.py` already enforces.

## 2. Architecture Overview & Impact

- `devkit_core.core.frontmatter.load_header` needs no code change: a LibYAML `ScannerError` ("exceeded maximum nesting
  depth") is a `yaml.YAMLError` with a `problem_mark`, so the existing branch already raises `FrontmatterError`
  ("invalid YAML frontmatter at document line L, column C: <parser text>"). The defect is the test that pins
  PyYAML 6.0.3's unlimited nesting and the contract that is silent on a library limit. Choice: keep the generic
  invalid-YAML branch instead of a nesting-specific message, because the parser's own problem text already names the
  nesting depth and a match on that text would bind devkit to one release's wording.
- `packages/devkit-core/tests/unit/core/test_frontmatter.py` replaces the version-bound test with three tests (section 6).
- Living Spec: `CAP-DOCS-document-model#frontmatter-grammar` gains the nesting-limit sentence; the `devkit_core.core.frontmatter`
  row of `docs/development/reference/core.md` names the library limit beside "nesting too deep to parse".
- Design, domain and operations: unaffected. The change adds no persisted format, identity, ordering or code;
  `docs/architecture/` has no statement on YAML nesting (searched for "nesting", "LibYAML" and "PyYAML": only
  `ARCH-04-1-ecosystem-boundaries`' unrelated "nesting is unavailable" for subagents matches).
- No new dependency; the PyYAML requirement stays `pyyaml>=6.0.1`.

## 5. Error Handling & Edge Cases

- PyYAML 6.0.4 rejects the 1,000th open flow collection; 6.0.3 has no limit, so deep nesting there parses or, past
  Python's recursion limit during construction, hits the existing `RecursionError` branch ("nested too deeply").
- The forced limit in the tests: on a release exposing `yaml._yaml._set_max_nest_level` the fixture lowers the real
  limit and restores it; on an older release it substitutes a `yaml.CSafeLoader` subclass that raises the same
  `ScannerError` 6.0.4 raises (problem "exceeded maximum nesting depth", mark at the open bracket that reaches the
  limit). Both give the same message, so the assertion is exact on either release.

## 6. Verification & Test Plan

- AC-01: `test_nesting_past_the_parser_limit_is_invalid_yaml` (forced limit, `parse` and `load_header`, exact
  document line and column), marked `contract("CAP-DOCS-document-model#frontmatter-grammar")`.
- AC-02: `test_deep_nesting_is_parsed_or_invalid_yaml_without_switching_parsers` (10,000 levels, pure-Python
  `yaml.parser.Parser` made to fail on use).
- AC-03: `test_nesting_within_the_limit_parses` plus the existing tests of the module, unchanged.
- Each test is run under the workspace PyYAML 6.0.3 and under `uv run --with pyyaml==6.0.4`; the reproduction runs the
  old test under 6.0.4 at the unit's first head and is kept in the red envelope.
- AC-04, AC-05: `devkit rules check` and the reconcile review.
- Unit verification: lint, `just check`, `just test-affected`, `just smoke`, `devkit rules check`, `devkit sync --check`,
  `git diff --check`.
