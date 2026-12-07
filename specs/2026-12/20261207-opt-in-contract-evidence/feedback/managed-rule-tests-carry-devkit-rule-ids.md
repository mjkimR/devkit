---
id: FB-managed-rule-tests-carry-devkit-rule-ids
title: Managed rule tests carry devkit's own contract rule IDs into consumer projects
scope: repo
kind: friction
category: tool-error
target: devkit rules test
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-07
---

# [FB-managed-rule-tests-carry-devkit-rule-ids] Managed rule tests carry devkit's own contract rule IDs into consumer projects

## 1. Friction / Question (friction, question)

- **Context**: Planning `SPEC-opt-in-contract-evidence`, which makes the `devkit-contract` plugin warn instead of
  failing collection; a challenger round traced how `devkit rules test` runs shipped rule tests.
- **Expectation**: a rule's tests "depend on its folder alone" (`RunRuleTestsUseCase` docstring), so they run the same
  in any project that installs the rule.
- **Actual**: about 30 shipped rule test files carry `@pytest.mark.contract("CAP-...#...")` naming devkit's own
  capability rules. `devkit rules test` isolates configuration (`-c os.devnull`) but the autoloaded plugin still
  resolves markers against the devkit project containing the rule folder, which in a consumer project is the
  consumer's, where those IDs do not resolve. Today that should be a collection error of each such module; after the
  proposal it is one non-actionable warning per marker, whose opt-out hint does not apply.
- **Workaround (or Interpretation Chosen)**: the proposal's consumer note says these warnings need no action; the
  runner is outside its boundaries.
- **Suggestion**: have `devkit rules test` pass `-p no:devkit-contract` plus a `contract` marker declaration (or the
  plugin skip resolution for managed rule folders), or keep `contract` markers out of shipped rule tests.

## Diagnostic Details

- **Reproduction**: unknown; not run in a consumer project. Derived from source reading.
- **Expected / Actual**: expected shipped rule tests to pass in a consumer / expected (unverified) collection errors
  today and warnings after the proposal.
- **Versions**: plan branch of `SPEC-opt-in-contract-evidence` at `209ff0796`.
- **Conditions**: a consumer project with installed managed rules running `devkit rules test`.
- **Workarounds Attempted**: not attempted.
- **Related Assets**: `packages/devkit/src/devkit_agt/features/rules/usecases/rule_tests.py`,
  `.devkit/managed/docs/rules/document_summary/tests/test_rule.py`, `CAP-DOCS-contract-evidence` section 3.1.

## Evidence

```text
rule_tests.py: "Each run is isolated from the project: no configuration file is read (-c os.devnull) and the rule
folder is the root and the conftest boundary"
.devkit/managed/docs/rules/document_summary/tests/test_rule.py:37: @pytest.mark.contract("CAP-DOCS-document-model#summary")
rg -c 'pytest.mark.contract' over managed and bundled rule tests: 30 files
```

- **Disposition**: session dev-feedback-hygiene-fixes (`packages/devkit/src/devkit_agt/features/rules/usecases/rule_tests.py`, rules reference): reproduced in a consumer project (139 `ContractMarkerWarning: DOCS_ID_UNRESOLVED` across 14 managed rules, exit 0); `devkit rules test` now runs with `-p no:devkit-contract` and declares the `contract` marker; verified by `test_contract_markers_in_rule_tests_resolve_nothing_in_the_running_project` under `-W error --strict-markers`, red before and green after.
