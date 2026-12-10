---
reconcile_id: REC-yaml-nesting-limit
status: resolved
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/development/reference/core.md
    resolution: modified
  - file: docs/decisions/2026-12/20261203-contract-marker-plugin.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-warning-contract-validation.md
    resolution: modified
formal_docs:
  design: "none: no document under docs/designs mentions LibYAML, PyYAML or YAML nesting; the frontmatter grammar is owned by CAP-DOCS-document-model"
  domain: "none: no domain term is introduced or renamed; the change states how an existing parse error covers a library limit"
  operations: "none: no operations document states YAML parsing behavior; the PyYAML requirement and the smoke script are unchanged"
---

# Reconcile: `SPEC-yaml-nesting-limit`

## Living Spec impact

- `CAP-DOCS-document-model#frontmatter-grammar`: gains the sentence "IF frontmatter is nested past the installed YAML
  library's nesting limit, THEN it MUST be reported as invalid YAML like any other parse error, with the parser mark
  and the parser's problem text, and MUST NOT be parsed again with another parser." The implementation already did
  this: `load_header` turns LibYAML's `ScannerError` (a `yaml.YAMLError` with a `problem_mark`) into
  `FrontmatterError("invalid YAML frontmatter at document line L, column C: ...")`; production code is unchanged. The
  rule's cited test file `packages/devkit-core/tests/unit/core/test_frontmatter.py` holds the forced-limit test
  (marked with this rule), the any-release 10,000-level test (also marked) and the within-limit test, passing under
  PyYAML 6.0.3 and 6.0.4. The rule names no PyYAML release, since the default limit belongs to the library.
- `docs/development/reference/core.md`, `devkit_core.core.frontmatter` row: the rejected inputs now name nesting past
  the YAML library's limit, with the release facts (6.0.4's LibYAML parser stops at 1,000 levels; 6.0.3 sets none).
- `ADR-contract-marker-plugin`: wording repair only. Clause 7 and section 6 name `devkit-dist` and `devkit-core` as the
  packages declaring the `contract` marker in ini; clause 8 and the `just test-dist` Consequences bullet add
  devkit-core's smoke foundation run as the same kind of run without `devkit-docs`. Each decision (no
  `required_plugins`, `--strict-markers` everywhere, a package run without the plugin declares the marker) is
  unchanged; `CAP-DOCS-contract-evidence#workspace-configuration` and
  `packages/devkit-docs/tests/integration/package/test_pytest_configuration.py` already hold this two-package set.
- `ADR-warning-contract-validation` section 1 (context): names both declaring configurations; its outcome clauses are
  unchanged. Clause 8's "keeps declaring the marker" about devkit-dist stays true and was left as written.
- Architecture: `ARCH-07-deployment` (CSafeLoader requirement, `YAML_BINDING_UNAVAILABLE`) and `ARCH-05-1-containers`
  (PyYAML dependency) state nothing about nesting; both remain accurate. No `[planned]` rule or `status: planned`
  document exists in the targets' changed passages.
- Entrypoints: none changed. The rule's entrypoints (`frontmatter.py`, `yaml.py`) are untouched; only a test and
  documents changed.

## Source feedback

- `FB-pyyaml-604-nesting-depth-smoke`: resolved, without a PyYAML pin by the user's decision. The old test fails
  under PyYAML 6.0.4 (red-01), the new tests pass under 6.0.3 and 6.0.4 (green-01), review-01 confirmed the forced
  limit uses LibYAML's own limit on 6.0.4, and `just smoke` passes end to end with 6.0.4 in its foundation venv
  (final-report-01).

## Deferred work

None.
