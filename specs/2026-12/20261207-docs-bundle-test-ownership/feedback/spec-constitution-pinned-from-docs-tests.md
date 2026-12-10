---
id: FB-spec-constitution-pinned-from-docs-tests
title: A devkit-docs test pins spec bundle constitution text
scope: repo
kind: suggestion
category: instruction-conflict
target: packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-spec-constitution-pinned-from-docs-tests] A devkit-docs test pins spec bundle constitution text

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `test_inventory_and_guidance_have_independent_ownership` in the devkit-docs test tree ends by
  reading the spec bundle's `AGENTS.md.jinja` source through a sibling-package path and asserting two of its SDD
  history obligations ("changed decision" with "new ADR", "`status: completed`" with "in place as history"). This is
  the reverse direction of `FB-docs-bundle-guidance-pinned-from-spec-tests`, which `SPEC-docs-bundle-test-ownership`
  resolved for devkit-spec tests that pinned docs bundle text.
- **Proposed Procedure**: Move the two spec constitution assertions into a devkit-spec bundle test (for example under
  `packages/devkit-spec/tests/integration/bundles/spec/`), keeping the docs-side marker checks in place, so a spec
  constitution change stays inside devkit-spec's write scope.
- **Expected Benefit**: A payload scoped to `packages/devkit-spec/tests/` for a spec constitution edit finds every test
  that pins it; no cross-package scope extension.
- **Cost & Risk**: Low; one test split. The assertions document why the docs bundle may omit lifecycle markers, so the
  moved test needs a comment naming that relationship.
- **Attempted**: Not attempted; outside the inventory of `SPEC-docs-bundle-test-ownership`, which covered devkit-spec
  tests reading docs bundle files only.

## Evidence

```text
test_distribution.py:76: spec = BUNDLE.parents[5] / "devkit-spec/src/devkit_spec/bundles/spec/bundle"
test_distribution.py:78: constitution = (spec / "AGENTS.md.jinja").read_text()
test_distribution.py:79-80: assert_rule(constitution, "changed decision", "new ADR", ...); assert_rule(constitution, "`status: completed`", ...)
```

## Disposition

- **Disposition**: dev-repo-hygiene-fixes (`packages/devkit-docs/tests/integration/bundles/docs/test_distribution.py`,
  `packages/devkit-spec/tests/integration/bundles/spec/test_lifecycle_history_guidance.py`): the two spec
  constitution assertions moved to a devkit-spec bundle test that names its relationship to the docs-side marker
  checks, which stay in place; verified by `test_constitution_keeps_decision_and_spec_history` and
  `test_inventory_and_guidance_have_independent_ownership`.
