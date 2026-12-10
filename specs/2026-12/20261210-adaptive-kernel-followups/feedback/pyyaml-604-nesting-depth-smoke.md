---
id: FB-pyyaml-604-nesting-depth-smoke
title: PyYAML 6.0.4 rejects the deep nesting a devkit-core frontmatter test expects
scope: repo
kind: friction
category: tool-error
target: packages/devkit-core/tests/unit/core/test_frontmatter.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-10
---

# [FB-pyyaml-604-nesting-depth-smoke] PyYAML 6.0.4 rejects the deep nesting a devkit-core frontmatter test expects

## 1. Friction / Question (friction, question)

- **Context**: Confirming `just smoke` end to end for `SPEC-adaptive-kernel-followups` after the `contract` marker fix.
- **Expectation**: The foundation-only stage passes once its tests collect.
- **Actual**: The stage's fresh venv resolves PyYAML 6.0.4 (the workspace lock pins 6.0.3; `packages/devkit-core`
  declares `pyyaml>=6.0.1`). Its LibYAML `CSafeLoader` raises `ScannerError: exceeded maximum nesting depth` on
  10,000-level flow nesting, so `test_libyaml_accepts_deeply_nested_yaml_without_switching_parsers` fails and
  `just smoke` exits 1 before the toolkit-only stage. A consumer installing the released devkit-core wheel with
  PyYAML 6.0.4 gets a `FrontmatterError` for such a header instead of a parse.
- **Workaround (or Interpretation Chosen)**: Not fixed (outside the unit's scope). The later smoke stages were run from
  an ignored copy of the script that pins `pyyaml==6.0.3` in the foundation venv.
- **Suggestion**: Decide the supported behavior: pin `pyyaml<6.0.4`, or make the test (and the frontmatter contract)
  accept LibYAML's nesting limit as an invalid-YAML report, as its own bugfix.

## Evidence

```text
foundation venv: pyyaml-6.0.4; workspace uv.lock: pyyaml 6.0.3
FAILED packages/devkit-core/tests/unit/core/test_frontmatter.py::test_libyaml_accepts_deeply_nested_yaml_without_switching_parsers
yaml.scanner.ScannerError: while increasing flow level / exceeded maximum nesting depth (line 1, column 1003)
1 failed, 334 passed, 1 skipped; just smoke exit 1
```

## Disposition

- **Disposition**: Resolved directly by `SPEC-yaml-nesting-limit`, without a PyYAML pin by the user's decision.
  `CAP-DOCS-document-model#frontmatter-grammar` states that frontmatter nested past the installed YAML library's
  nesting limit is invalid YAML, reported through `FrontmatterError` with the parser mark and never parsed with another
  parser. The release-bound test is replaced by a forced-limit test, an any-release 10,000-level test and a
  within-limit test, all passing under PyYAML 6.0.3 and 6.0.4.
- **Verification**: the old test fails under `uv run --with pyyaml==6.0.4` (`envelopes/red-01.yaml` of that spec), the
  new tests pass under both releases (`envelopes/green-01.yaml`) and `just smoke` passes end to end with PyYAML 6.0.4
  in its foundation venv (`envelopes/final-report-01.yaml`).
