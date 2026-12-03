---
id: PLAN-contract-evidence-docs
spec: SPEC-contract-evidence-docs
---

# Technical Plan: `SPEC-contract-evidence-docs` Contract evidence backfill for devkit-docs and devkit-viewer tests

## 1. Constitution & Invariant Review

None. The change adds `contract` markers to existing tests only, in the form `SPEC-contract-test-marker` delivered
(CAP-DOCS-contract-evidence); no source, architecture or capability text changes, and no `MUST` is touched.

## 2. Architecture Overview & Impact

- Target Area: capabilities/documents/

| Group | Paths | Rules read against |
| --- | --- | --- |
| devkit-docs core tests | `packages/devkit-docs/tests/` | CAP-DOCS-* (all five with rules), CAP-GOV-spec-rules, CAP-TRACE-code-entrypoints |
| docs bundle rule tests | the 11 `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/*/tests/` folders | the same, counting a `RULE-...` test only when the capability rule states that check's behavior |
| devkit-viewer tests | `packages/devkit-viewer/tests/` | CAP-VIEW-repository-viewer |

The three groups share no test file, so they are tagged in parallel by nested subagents with disjoint file sets and
reviewed together. Bundle rule test folders are bundle sources: after a change there `devkit sync` runs and every
tracked file it writes is committed as sync output. Living Spec impact: none expected; the evidence report reads the
markers at collection, so no document changes. Design, domain and operations: unaffected, since no behavior changes.

### Planned Boundaries:
- `packages/devkit-docs/tests/`
- `packages/devkit-viewer/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/capability_rule_ids/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/code_entrypoints/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/decision_supersession/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_reference/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/document_summary/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/id_convention/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/spec_format/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/steering_documents/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/traceability_link/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_coverage/tests/`
- `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/ux_links/tests/`

### Excluded Boundaries:
- `docs/decisions/`
- `specs/`

## 3. Component & Interface Design

Marker form, as CAP-DOCS-contract-evidence defines it: `@pytest.mark.contract("CAP-X-y#slug", ...)` on a test
function, or `pytestmark = pytest.mark.contract(...)` on a module or class whose every test verifies the rule. One
test may name several rules. Implementation choice: function-level markers by default, because most test modules
mix rules; a class marker is used only when every method verifies the same rule.

## 4. Error Handling & Edge Cases

- An unresolved or malformed marker argument fails collection of that module (`CONTRACT_MARKER_INVALID` or a
  `DOCS_ID_*` / `DOCS_RULE_*` code); the full collection run catches it.
- A test that asserts a rule only in some parametrized cases is not tagged.
- A test already carrying `skip` or `xfail` would be counted as excluded; such tests are not tagged.

## 5. Verification & Test Plan

| Scenario | Check |
| --- | --- |
| AC-01 | `uv run pytest --collect-only -q` (exit `0`, no collection error) |
| AC-02 | `git diff 5885d790b -- <owned test paths>` read for added lines; `just test-affected --base 5885d790b` (full fallback kept) |
| AC-03 | `code-reviewer` sample of tagged pairs, at least one per tagged capability and ten overall |
| AC-04 | `uv run devkit docs evidence --area documents|viewer|traceability|governance -n 0` before (baseline 0, measured at `5885d790b`) and after |

Also `uv run devkit rules check --ci --base 5885d790b`, `git diff --check`, `devkit sync --check` and `ruff` on the
touched test files.
