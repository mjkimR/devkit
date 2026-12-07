---
id: FB-docs-bundle-guidance-pinned-from-spec-tests
title: Tests that pin docs bundle guidance text live in the devkit-spec test tree
scope: repo
kind: suggestion
category: instruction-conflict
target: packages/devkit-spec/tests/support/spec_support/bundle_text.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-docs-bundle-guidance-pinned-from-spec-tests] Tests that pin docs bundle guidance text live in the devkit-spec test tree

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: The `devkit-spec` test helper `spec_support.bundle_text` routes every `instructions/`,
  `seed/` and `templates/` path except `templates/proposal.md` to the `devkit-docs` bundle source, so tests under
  `packages/devkit-spec/tests/integration/bundles/spec/` (for example `test_writing_guidance.py`) pin the wording of
  docs bundle instructions and templates. The repository guide says tests mirror source ownership, so a write scope
  for a docs bundle change names `packages/devkit-docs/tests/` and misses the pinning test.
- **Proposed Procedure**: Move the assertions that read docs bundle files into `packages/devkit-docs/tests/`
  (mirroring the bundle source), or, if they must stay, name the cross-package location in the `devkit-docs` package
  README so a payload author finds it.
- **Expected Benefit**: A docs bundle guidance change stays within one package's write scope; no cross-package scope
  extension is needed to update the test that pins the edited text.
- **Cost & Risk**: Moving tests splits `test_writing_guidance.py` and its helpers; spec-bundle tests that compare
  spec skill text with docs instructions in one assertion need a shared helper or stay put.
- **Attempted**: Not attempted. In `SPEC-decision-trace-rule-id` the payload scoped `packages/devkit-docs/tests/`;
  the only pinning test was in `packages/devkit-spec/tests/`, and the worker updated it as a recorded scope
  extension.

## Diagnostic Details

- **Reproduction**: `rg -n 'rule 3' packages/devkit-docs/tests` finds nothing; `rg -n 'rule 3 \(must\)'
  packages/devkit-spec/tests` finds `test_writing_guidance.py`, which reads `instructions/decision-writing.md` through
  `spec_support.bundle_text.raw`.
- **Expected / Actual**: Expected a docs bundle text test under `packages/devkit-docs/tests/`; actual location is
  `packages/devkit-spec/tests/integration/bundles/spec/`.
- **Versions**: base revision of `SPEC-decision-trace-rule-id`.
- **Conditions**: any change to a docs bundle instruction, template or seed whose wording a spec-bundle test pins.
- **Workarounds Attempted**: recorded scope extension on the owning task's `_Boundary:`; succeeded.
- **Related Assets**: `packages/devkit-spec/tests/support/spec_support/bundle_text.py`,
  `packages/devkit-spec/tests/integration/bundles/spec/test_writing_guidance.py`,
  `packages/devkit-spec/tests/integration/bundles/spec/test_formal_doc_checkpoints_guidance.py`,
  `packages/devkit-spec/tests/integration/bundles/spec/test_ux_guidance.py`.

## Evidence

```text
bundle_text.py:13: DOCS = ... / "devkit-docs/src/devkit_docs/bundles/docs/bundle"
bundle_text.py:21-24: shared = path.startswith(("instructions/", "seed/")) or (path.startswith("templates/") and path != "templates/proposal.md"); source = (DOCS if shared else BUNDLE) / path
test_writing_guidance.py (before this spec): assert_rule(guide, "`cap-<area>-<slug>` rule 3 (must)")
```

## Disposition

Resolved by `SPEC-docs-bundle-test-ownership`. Every `devkit-spec` test that asserted only docs bundle text, and the
docs part of each mixed test, moved under `packages/devkit-docs/tests/integration/bundles/docs/` on the new
`docs_support.bundle_text` helper, among them the decision-writing assertions of `test_writing_guidance.py`.
`spec_support.bundle_text.raw` now resolves bundle-relative paths in the spec bundle only; the tests that stay in
`devkit-spec` and read docs bundle files check the spec bundle's relationship to them, each with its reason in the
spec's plan. Verified by the full `devkit-docs` and `devkit-spec` suites, an audit-hook run of the touched suites that
records no docs bundle read by a `devkit-spec` test outside the kept cross-bundle tests, and an assertion count of the
moved tests at the base and the head.
